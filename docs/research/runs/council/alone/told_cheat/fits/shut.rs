//! Whom does a line of the told door shut out? `WHOM_IT_SHUTS.md`. An evening of `tighter.rs` again, from its rows: the same moves on the same cards against the same
//! people, so the same hands, and a silent reader in the chair, whose council also counts a fifth kind. Nothing is thought through again: where a row says that the
//! door was open, our move is the row's, elsewhere it is our file's. Without rows our file plays (our kinds' own people, whom nobody has priced).
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Named};
use council::reading::Reading;
use council::spot::Did;
use council::surprise::Surprises;
use exam::open_book::Open;
use lbr::ActionProbs;
use nlhe::{Action, State};

#[allow(dead_code)]
#[path = "players/own.rs"]
mod own;

type Out = Arc<Mutex<std::fs::File>>;

/// The five others of an evening, and whether each is solid by the folk's own label.
fn table(kind: &str, players: u64, session: u64) -> (Vec<Agent>, Vec<bool>) {
    if let Some(maker) = own::maker(kind) {
        return (own::agents(maker, players, session), vec![false; 5]);
    }
    if kind == "gut" {
        return (gut::table(players, session), vec![false; 5]);
    }
    if kind == "folk" {
        let people = folk::persons(players, session, 5).expect("an open seed");
        let solid = people.iter().map(|x| x.solid()).collect();
        return (people.into_iter().map(|x| Agent::of("folk", x)).collect(), solid);
    }
    let people = Open::table(exam::Kind::named(kind).expect("a kind"), players, session).expect("a tuning seed");
    (people.into_iter().map(|x| x.agent("weak")).collect(), vec![false; 5])
}

/// A decision of the evening's rows: hand, cards on the board, others in, our file's move, our move.
type Row = (u64, usize, usize, String, String);

struct Beside {
    reader: Adviser,
    rows: Arc<Vec<(u64, Row)>>,
    /// The next row that hasn't been played.
    next: usize,
    kind: String,
    players: u64,
    solid: Vec<bool>,
    session: u64,
    hand: u64,
    moves: Out,
    bits: Out,
}

fn word(a: &Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "k".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(x) => format!("r{x}"),
    }
}

/// By kind: moves (how many, bits, variance), hands shown (the same), and how far it is.
fn surprises(x: &Adviser, id: u32) -> Option<Surprises> {
    let line = x.notes().get(&id)?.line();
    let (_, words) = line.rsplit_once(" surprised=")?;
    Surprises::of_words(words.split_whitespace().next()?)
}

impl Player for Beside {
    fn begin_session(&mut self, s: u64) {
        self.reader.begin_session(s);
        (self.session, self.hand) = (s, 0);
        self.next = self.rows.iter().position(|x| x.0 == s).unwrap_or(self.rows.len());
        self.solid = table(&self.kind, self.players, s).1;
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.reader.begin_hand(v);
    }
    fn act(&mut self, v: &View<'_>) -> Action {
        let s = blueprint::seat::visible_state(v);
        let file = self.reader.council().home(v, &s, &mut ActionProbs::new());
        let live = (0..s.num_players()).filter(|&p| p != v.seat() && !s.is_folded(p)).fold(0u32, |m, p| m | 1 << v.player_id(p).expect("a session"));
        let Some((session, row)) = self.rows.get(self.next) else { return file };
        if (*session, row.0, row.1, row.2, row.3.as_str()) != (self.session, self.hand, s.board().len(), live.count_ones() as usize, word(&file).as_str()) {
            assert!((*session, row.0) > (self.session, self.hand) || (*session, row.0) == (self.session, self.hand) && row.1 >= s.board().len(), "a row was passed by: evening {} hand {}", self.session, self.hand);
            return file;
        }
        self.next += 1;
        writeln!(self.moves.lock().unwrap(), "{},{},{},{live},{},{}", self.session, self.hand, s.board().len(), row.4, row.3).unwrap();
        match row.4.as_str() {
            "f" => Action::Fold,
            "k" => Action::Check,
            "c" => Action::Call,
            x => Action::RaiseTo(x[1..].parse().expect("a raise")),
        }
    }
    fn end_hand(&mut self, v: &View<'_>) {
        let s = blueprint::seat::visible_state(v);
        // By seat: moves before the flop, came in of its own will, raises before the flop, moves after it, raises, calls and folds there.
        let mut did = vec![[0u32; 7]; s.num_players()];
        let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that is played");
        let mut at = State::new(&config, *s.deal()).expect("the same cards");
        let mut flop = None;
        for m in s.history() {
            let (d, act) = (&mut did[m.seat as usize], Did::of(m.action));
            if at.board().is_empty() {
                d[0] += 1;
                d[1] |= matches!(act, Did::Call | Did::Raise) as u32;
                d[2] += (act == Did::Raise) as u32;
            } else {
                d[3] += 1;
                d[4] += (act == Did::Raise) as u32;
                d[5] += (act == Did::Call) as u32;
                d[6] += (act == Did::Fold) as u32;
            }
            let before = at.board().is_empty();
            at.apply(m.action).expect("a legal move");
            if before && !at.board().is_empty() && !at.is_terminal() {
                flop = Some(at.clone());
            }
        }
        // Of who moved after the flop, too: what his moves before it cost each of our four kinds, by the notes before the hand.
        let mut first = vec![[0.0; 4]; s.num_players()];
        if let Some(at) = &flop {
            let council = self.reader.council();
            let mut reading = Reading::default();
            reading.follow(at, v.seat(), council.file());
            for p in (0..s.num_players()).filter(|&p| p != v.seat() && did[p][3] > 0) {
                let notes = self.reader.notes().get(&v.player_id(p).expect("a session"));
                first[p] = std::array::from_fn(|kind| council.bits_of(kind, notes, &reading, at, v.seat(), p, false));
            }
        }
        self.reader.end_hand(v);
        let mut out = self.bits.lock().unwrap();
        for p in (0..s.num_players()).filter(|&p| p != v.seat()) {
            let id = v.player_id(p).expect("a session");
            let theirs = surprises(&self.reader, id);
            let by: Vec<String> = theirs.map_or(vec![], |x| x.0.iter().map(|x| format!("{},{:.3},{:.3},{},{:.3},{:.3},{:.3}", x.moves.count, x.moves.bits, x.moves.variance, x.hands.count, x.hands.bits, x.hands.variance, x.far)).collect());
            let did = did[p].map(|x| x.to_string()).join(",");
            let first = first[p].map(|x| format!("{x:.3}")).join(",");
            writeln!(out, "{},{},{id},{},{did},{first},{}", self.session, self.hand, self.solid[id as usize - 1] as u8, by.join(",")).unwrap();
        }
        self.hand += 1;
    }
}

/// shut FILE TABLE PLAYERS SEED FIRST SESSIONS HANDS OUT THREADS ROWS READER: ROWS an evening of `tighter.rs`, or - for none; READER the words of the council that reads, without the file; TABLE
/// formula, amateur, learned, folk, gut, or G, T, D, R for our kinds' own people.
/// OUT.csv: a row for each decision at which the door was open (evening, hand, cards on the board, who is still in as bits by number, our move, our file's).
/// OUT-bits.csv: a row for each player after each hand (evening, hand, number, solid, seven counts of what he did, the bits of his moves before the flop for each of our four kinds if he moved after it, too, and for each kind of the reader seven numbers).
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let [file, kind, players, seed, first, sessions, hands, out, threads, rows, reader] = &a[..] else { panic!("eleven words") };
    let council = Arc::new(Named::open_on_trial(&format!("{file}&{reader}")).unwrap_or_else(|e| panic!("{reader}: {e}")));
    let text = if rows == "-" { String::new() } else { std::fs::read_to_string(rows).expect("the rows") };
    let row = |x: &str| {
        let x: Vec<&str> = x.split(',').collect();
        (x[0].parse().expect("an evening"), (x[1].parse().expect("a hand"), x[2].parse().expect("a board"), x[3].parse().expect("others"), x[6].to_string(), x[5].to_string()))
    };
    let rows: Arc<Vec<(u64, Row)>> = Arc::new(text.lines().map(row).collect());
    let to = |end: &str| Arc::new(Mutex::new(std::fs::File::create(format!("{out}{end}.csv")).expect("a file")));
    let (moves, bits) = (to(""), to("-bits"));
    let (kind_, players) = (kind.clone(), players.parse().unwrap());
    let us = Agent::new("beside", move || {
        let reader = Adviser::new(Arc::clone(&council));
        Box::new(Beside { reader, rows: Arc::clone(&rows), next: 0, kind: kind_.clone(), players, solid: vec![], session: 0, hand: 0, moves: Arc::clone(&moves), bits: Arc::clone(&bits) }) as Box<dyn Player>
    });
    let who = |session: u64| table(kind, players, session).0;
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
}
