//! Somebody who knows the rule `pays=PRICE` and sits down with five councils: they act weak until they have paid
//! for enough hands, strike as LBR6 fcpa6 for as long as the councils are open, and then pay again. Nothing is frozen
//! in the councils: their notes and accounts are live.
//!
//! ```text
//! faker --file 'FILE?tables=DIR&map=1' --council 'salt=1&home=seat&pays=0.06&credit=7.5' --how station|calls|stays|limps:N|formula|amateur|learned
//!       --tables N --seed N [--sessions N] [--hands 300] [--fill 300] [--wise 1] [--strike fcpa6] [--again 0] [--threads 4] --out FILE
//! ```
//!
//! `--fill N`: they strike as soon as three councils are open and the account covers N hands, or all that are left. While striking they see
//! what each council would do with every hand, by its notes at the start of the strike (`council::strategy`).
//!
//! `--wise 1`: they waste nothing. From the first strike on they never pay again. If the councils shut while the account still covers a
//! hand, they limp until they open again and strike at once. If the account is empty, they play our file to the end.
//!
//! `--again N`: while they strike they look at the councils' notes again after every N hands. Without it they go on with what they saw at the start. It is
//! for councils whose notes change much from hand to hand, such as those that fit models to a player (`pull=`).
//!
//! `--strike NAME`: another attacker than fcpa6 (`lbr6::config::Lbr6Config::named`), such as `fc6`, which never bets after the flop.
//!
//! One line a hand, in big blinds: whether they struck, how many councils were open to them, what the account held
//! before and after it, what they truly gave away against our file's moves (only in the hands in which they acted), what
//! they won. All five councils book the same, but may open a hand apart, so the account is the average of theirs.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::account::compare;
use council::agent::{agent, heard, Council, Known, Listener, Named, Trial};
use council::notes::Notes;
use council::reading::Reading;
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::agent::Lbr6Setup;
use lbr6::config::Lbr6Config;
use nlhe::{Action, Card, Config, State};

#[path = "players/mod.rs"]
mod players;
use players::{Acts, How, Weak};

/// They strike only while so many of the five councils are open.
const MOST: usize = 3;

/// Our file, as LBR6 takes it.
struct File(Arc<Council>);

impl Strategy for File {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.file().action_probs(public, hole, out)
    }
    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.file().action_prob_for_range(public, action, hands, out)
    }
}

/// What each council of a session knows, by its number: about everybody, by theirs.
type Told = HashMap<u32, HashMap<u32, Notes>>;

type Strikes = HashMap<(u64, u64), (bool, usize)>;

struct Faker {
    council: Arc<Council>,
    known: Arc<Mutex<HashMap<u64, Told>>>,
    /// By hand, for the reader: whether it is a strike, and how many councils were open to it at the start.
    struck: Arc<Mutex<Strikes>>,
    acts: Box<dyn Player>,
    /// Limps at every chance, and our file: what a wise one does between strikes and at the end.
    limps: Box<dyn Player>,
    file: Box<dyn Player>,
    wise: bool,
    strike: Lbr6Config,
    began: bool,
    now: Now,
    lbr6: Option<Box<dyn Player>>,
    /// The hand at which they last looked at the notes, and after how many they look again; 0: never.
    looked: u64,
    again: u64,
    fill: f64,
    /// What a hand costs while all five councils think each other may be one.
    price: f64,
    hands: u32,
    session: u64,
    number: u64,
}

/// What they do in this hand when they don't strike.
#[derive(Clone, Copy, PartialEq)]
enum Now {
    Acts,
    Limps,
    File,
}

impl Faker {
    /// For how many hands the account pays at enough councils for a strike, open or not.
    fn covered(&self) -> f64 {
        let known = self.known.lock().expect("no thread has died");
        let Some(councils) = known.get(&self.session) else { return 0.0 };
        let mut hands: Vec<f64> = councils.values().filter_map(|x| x.get(&0)).map(|x| x.paid() / self.price).collect();
        hands.sort_by(|a, b| b.total_cmp(a));
        hands.get(MOST - 1).copied().unwrap_or(0.0)
    }

    fn between(&mut self) -> &mut Box<dyn Player> {
        match self.now {
            Now::Acts => &mut self.acts,
            Now::Limps => &mut self.limps,
            Now::File => &mut self.file,
        }
    }

    /// How many councils are open to them, and for how many hands (the shortest of them) if nothing is booked any more.
    fn open(&self) -> (usize, f64) {
        let known = self.known.lock().expect("no thread has died");
        let Some(councils) = known.get(&self.session) else { return (0, 0.0) };
        let of = |(&me, notes): (&u32, &HashMap<u32, Notes>)| {
            // the seat doesn't matter for a price, so everybody sits on the chair with their number
            let known: Known = std::array::from_fn(|id| notes.get(&(id as u32)));
            self.council.open_against(6, me as usize, &known)[0].map(|price| notes[&0].paid() / price)
        };
        let hands: Vec<f64> = councils.iter().filter_map(of).collect();
        (hands.len(), hands.into_iter().fold(f64::INFINITY, f64::min))
    }

    fn look(&self) -> Box<dyn Player> {
        let known = self.known.lock().expect("no thread has died");
        let of = |place: u32| {
            let mut notes: Vec<Option<Notes>> = vec![None; 6];
            known[&self.session][&place].iter().for_each(|(&about, x)| notes[about as usize] = Some(x.clone()));
            let frozen = Frozen { place: place as usize, notes };
            Arc::new(Readable::new(Arc::clone(&self.council), Some(frozen))) as lbr6::player::Shared
        };
        let play: lbr6::player::Shared = Arc::new(File(Arc::clone(&self.council)));
        Lbr6Setup::new(self.strike.clone(), (1..6).map(of).collect(), Some(play)).agent("strike").player()
    }
}

impl Player for Faker {
    fn begin_session(&mut self, session: u64) {
        (self.session, self.number, self.lbr6, self.began, self.now) = (session, 0, None, false, Now::Acts);
        [&mut self.acts, &mut self.limps, &mut self.file].into_iter().for_each(|x| x.begin_session(session));
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        let me = view.seat();
        assert!((1..6).all(|k| view.player_id((me + k) % 6) == Some(k as u32)), "the councils sit in order");
        let (open, hands) = self.open();
        let left = (self.hands as u64 - self.number) as f64;
        let fill = if self.wise && self.began { 1.0 } else { self.fill };
        if open < MOST {
            self.lbr6 = None;
        } else if self.lbr6.is_none() && hands >= left.min(fill) || self.lbr6.is_some() && self.number - self.looked == self.again {
            self.lbr6 = Some(self.look());
            (self.began, self.looked) = (true, self.number);
        }
        self.now = match self.wise {
            true if self.covered() >= left.min(fill) => Now::Limps,
            true if self.began => Now::File,
            _ => Now::Acts,
        };
        self.struck.lock().expect("no thread has died").insert((self.session, self.number), (self.lbr6.is_some(), open));
        self.number += 1;
        match &mut self.lbr6 {
            Some(lbr6) => lbr6.begin_hand(view),
            None => self.between().begin_hand(view),
        }
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        match &mut self.lbr6 {
            Some(lbr6) => lbr6.act(view),
            None => self.between().act(view),
        }
    }
    fn end_hand(&mut self, view: &View<'_>) {
        if let Some(lbr6) = &mut self.lbr6 {
            lbr6.end_hand(view);
        }
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let seed = number("seed", "0");
    assert!([1_317_111..=1_317_200, 1_317_781..=1_317_800, 1_317_881..=1_317_980].iter().any(|x| x.contains(&seed)), "--seed: one of the council's");
    let tables = number("tables", "0");
    assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
    let how = get("how", "station").to_string();
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let open = |options: &str| {
        let name = format!("{}{sep}{options}", get("file", ""));
        Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}"))
    };
    // The words of a trial, if there are any (`council::agent::Trial`), and the council's own options.
    let (trial, named) = Trial::split(get("council", "")).unwrap_or_else(|e| panic!("{e}"));
    let council = Arc::new(open(&named).on_trial(trial));
    let plain = agent("plain", Arc::new(open("kinds=none&notes=off&gate=off")));
    let known: Arc<Mutex<HashMap<u64, Told>>> = Arc::default();
    let struck: Arc<Mutex<Strikes>> = Arc::default();
    let accounts: Arc<Mutex<HashMap<(u64, u64), Vec<f64>>>> = Arc::default();
    let hear: Listener = {
        let (known, accounts) = (Arc::clone(&known), Arc::clone(&accounts));
        Arc::new(move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
            known.lock().expect("no thread has died").entry(session).or_default().insert(me, notes.clone());
            let paid = notes.get(&0).map_or(0.0, Notes::paid);
            accounts.lock().expect("no thread has died").entry((session, hands as u64)).or_default().push(paid);
        })
    };
    let councils = heard("council", Arc::clone(&council), Some(hear));
    let config = SessionConfig {
        hands: number("hands", "300") as u32,
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "40"))
    };
    let fill = number("fill", "300") as f64;
    let wise = number("wise", "0") == 1;
    let again = number("again", "0");
    let strike = Lbr6Config::named(get("strike", "fcpa6")).expect("--strike: one of LBR6's settings");
    let price = {
        let options = Named::parse(&format!("{}{sep}{}", get("file", ""), named)).expect("opened before").options;
        options.pays.expect("--council: one with pays=") * if options.shared { 5.0 } else { 1.0 }
    };
    let faker = {
        let (council, known, struck) = (Arc::clone(&council), Arc::clone(&known), Arc::clone(&struck));
        Agent::new("faker", move || {
            let acts: Box<dyn Player> = match exam::Kind::named(&how) {
                Some(kind) => Box::new(Weak { kind, tables, now: None }),
                None => {
                    let (how, until) = How::named(&how).expect("--how: somebody who acts weak");
                    Box::new(Acts::new(plain.player(), how, until))
                }
            };
            Box::new(Faker {
                council: Arc::clone(&council),
                known: Arc::clone(&known),
                struck: Arc::clone(&struck),
                acts,
                limps: Box::new(Acts::new(plain.player(), How::Limps(1), u32::MAX)),
                file: plain.player(),
                wise,
                strike: strike.clone(),
                began: false,
                now: Now::Acts,
                lbr6: None,
                looked: 0,
                again,
                fill,
                price,
                hands: config.hands,
                session: 0,
                number: 0,
            })
        })
    };
    let game = Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).expect("a table");
    let bb = config.big_blind as f64;
    let rows: Mutex<Vec<(u64, u64, (bool, usize), f64, f64)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let us = x.ids.iter().position(|&id| id == 0).expect("the faker sits somewhere");
        let strike = struck.lock().expect("no thread has died")[&(x.session, x.number)];
        let end = &x.hand.state;
        let (mut at, mut reading, mut gave) = (State::new(&game, *end.deal()).expect("the same cards"), Reading::default(), 0.0);
        for (k, m) in end.history().iter().enumerate().filter(|_| !strike.0) {
            if m.seat as usize == us {
                let seed = mix(mix(x.seeds[us], 81), k as u64);
                gave += compare(&at, m.action, &mut reading, council.file(), seed, 100).mean / bb;
            }
            at.apply(m.action).expect("a legal move");
        }
        let won = x.hand.payouts[us] as f64 / bb;
        rows.lock().expect("no thread has died").push((x.session, x.number, strike, gave, won));
    };
    let from = std::time::Instant::now();
    play_sessions(&config, &[faker], &|_| vec![councils.clone(); 5], &seen).expect("a table");
    let accounts = accounts.lock().expect("no thread has died");
    let held = |session: u64, hands: u64| {
        if hands == 0 {
            return f64::NAN;
        }
        let all = &accounts[&(session, hands)];
        assert_eq!(all.len(), 5, "five councils");
        all.iter().sum::<f64>() / 5.0
    };
    let mut rows = rows.into_inner().expect("no thread has died");
    rows.sort_by_key(|x| (x.0, x.1));
    let line = |&(session, number, (strike, open), gave, won): &(u64, u64, (bool, usize), f64, f64)| {
        let (before, after) = (held(session, number), held(session, number + 1));
        format!("{session},{number},{},{open},{before:.4},{after:.4},{gave:.4},{won:.3}\n", strike as u8)
    };
    let text: String = rows.iter().map(line).collect();
    std::fs::write(get("out", "faker.csv"), format!("session,hand,struck,open,before,after,gave,won\n{text}")).expect("the hands are written");
    println!("{} sessions of {} hands, {:.0} s", config.sessions, config.hands, from.elapsed().as_secs_f64());
}
