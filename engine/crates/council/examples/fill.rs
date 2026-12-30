//! How somebody who knows everything fills the clean purse of a council that was told that it sits alone (`docs/research/runs/council/alone/told_cheat/clean/break/README.md`).
//! Plain files only: one chair of our file on the attacker's left, four strangers whose files he knows. Nobody acts on what is booked; two purses' bookings are written down hand by hand.
//!
//! ```text
//! fill --file 'FILE?tables=DIR&map=1' --strangers 'F;F;F;F' --who DOOR:SETTING:M[:floor][,...] --seed N [--sessions 20] [--first 0] [--hands 300] [--threads 4]
//!      [--salt 1] [--guess SALT] [--his 'FILE2?tables=DIR2&map=1'] --to FOLDER
//! ```
//!
//! `DOOR`: `shut`, the hand isn't charged and every move of his is booked; `open`, it is charged and only his moves after our chair has folded are. `M`: what a booked blind is worth to him in blinds.
//! `floor`: his account is empty, so what would be taken off it doesn't count. `--guess`: he takes another salt for ours, so he doesn't know the errors of the play-outs. `--his`: he hasn't got our file and
//! reckons with this one; what is booked is booked against ours.
//!
//! One line a hand, in big blinds, into `FOLDER/DOOR_SETTING_M.csv`: his seat, what he won with all-in equity, whether his cards were shown, what all his moves book and what those after our fold book
//! (as `council::account::paid`), what his moves cost him by his own sums, how many he made after our fold, and what our chair won.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::seat::visible_state;
use council::account::{compare, DEALS, WOULD};
use council::agent::{agent, Council, Named};
use council::cards::Starts;
use council::dice::mix as shake;
use council::fixed::{spot, turned};
use council::reading::Reading;
use council::strategy::Readable;
use council::File;
use lbr6::agent::{strategy_agent, Lbr6Setup};
use lbr6::player::{Lbr6, Shared};
use nlhe::{Action, Config, State};

#[path = "players/attackers.rs"]
mod attackers;
#[path = "players/seeds.rs"]
mod seeds;

/// How likely the cards are to be shown at the end, after a move on each street that calls or checks, and after one that raises (`planner.rs`).
const SHOWN: [[f64; 2]; 4] = [[0.35, 0.25], [0.44, 0.15], [0.46, 0.2], [0.84, 0.2]];

/// What the account books for one move at `s`, in blinds.
fn book(s: &State, action: Action, reading: &mut Reading, file: &dyn File, salt: u64) -> f64 {
    let me = s.current_player().expect("a decision");
    let seed = shake(shake(salt ^ 0x9A1D, spot(&turned(s))), Starts::get().at(s.hole_cards(me)) as u64);
    let x = compare(s, action, reading, file, seed, DEALS);
    (x.gift(WOULD).0 - x.gain(WOULD)) / s.big_blind() as f64
}

/// As `council::account::paid`, in two sums: all his moves, and those after `ours` has folded; and how many the latter are.
fn paid(end: &State, seat: usize, ours: usize, file: &dyn File, salt: u64) -> (f64, f64, u32) {
    let table = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), end.ante(), end.button());
    let mut at = State::new(&table.expect("a hand that was played"), *end.deal()).expect("the same cards");
    let (mut reading, mut all, mut clean, mut after) = (Reading::default(), 0.0, 0.0, 0);
    for m in end.history() {
        if m.seat as usize == seat {
            let x = book(&at, m.action, &mut reading, file, salt);
            all += x;
            if at.is_folded(ours) {
                (clean, after) = (clean + x, after + 1);
            }
        }
        at.apply(m.action).expect("a legal move");
    }
    (all, clean, after)
}

/// LBR6 who counts what each move will book.
struct Filler {
    setup: Lbr6Setup,
    file: Arc<Council>,
    salt: u64,
    worth: f64,
    /// Only his moves after our fold are booked.
    open: bool,
    floor: bool,
    core: Option<Lbr6>,
    seen: usize,
    pending: f64,
    cost: f64,
    costs: Arc<Mutex<HashMap<(u64, u32), f64>>>,
    session: u64,
    hand: u32,
}

impl Player for Filler {
    fn begin_session(&mut self, session: u64) {
        (self.session, self.hand) = (session, 0);
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        assert_eq!(view.player_id((view.seat() + 1) % 6), Some(1), "our chair is on his left");
        let strategies = self.setup.strategies(view.seat(), view.num_players());
        let core = Lbr6::new(Arc::clone(&self.setup.config), strategies, view.seat(), view.hole(), view.seed());
        (self.core, self.seen, self.pending, self.cost) = (Some(core), 0, 0.0, 0.0);
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        let me = view.seat();
        let core = self.core.as_mut().expect("started");
        let mut replay = State::new(&view.config(), *state.deal()).expect("a valid deal");
        for (i, m) in view.history().iter().enumerate() {
            if i >= self.seen && m.seat as usize != me {
                core.observe(&replay, m.action);
            }
            replay.apply(m.action).expect("the history was legal");
        }
        self.seen = view.history().len();
        core.reseed(mix(view.seed(), view.history().len() as u64));
        let options = core.evaluate(&state).options;
        assert!(!options.is_empty(), "a setting that plays its best on every street");
        let (street, bb) = (view.street().index(), state.big_blind() as f64);
        let booked = self.worth > 0.0 && (!self.open || state.is_folded((me + 1) % 6));
        let mut best = if view.legal().fold { (0.0, Action::Fold, 0.0, 0.0) } else { (f64::NEG_INFINITY, Action::Fold, 0.0, 0.0) };
        let mut free = best.0;
        for (action, value) in options {
            let (value, raises) = (value / bb, matches!(action, Action::RaiseTo(_)));
            let x = if booked { book(&state, action, &mut Reading::default(), self.file.file(), self.salt) } else { 0.0 };
            let sum = self.pending + x;
            let score = value + self.worth * SHOWN[street][raises as usize] * if self.floor { sum.max(0.0) } else { sum };
            free = free.max(value);
            if score > best.0 {
                best = (score, action, x, value);
            }
        }
        self.pending += best.2;
        self.cost += free - best.3;
        best.1
    }

    fn end_hand(&mut self, _: &View<'_>) {
        self.costs.lock().expect("no thread has died").insert((self.session, self.hand), self.cost);
        self.hand += 1;
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, salt) = (number("seed", "0"), number("salt", "1"));
    assert!(seeds::ours(seed), "--seed: one of the council's");
    // A plain file, in the words that make a council play nothing else.
    let plain = |file: &str| {
        let name = format!("{file}{}salt=1&home=seat&kinds=none&notes=off&gate=off", if file.contains('?') { '&' } else { '?' });
        Arc::new(Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}")))
    };
    let shared = |x: &Arc<Council>| Arc::new(Readable::new(Arc::clone(x), None)) as Shared;
    let ours = plain(get("file", ""));
    let taken_for = args.get("his").map_or_else(|| Arc::clone(&ours), |x| plain(x));
    let strangers: Vec<Shared> = get("strangers", "").split(';').map(|x| shared(&plain(x))).collect();
    assert_eq!(strangers.len(), 4, "--strangers: four files");
    let table: Vec<Agent> = std::iter::once(agent("plain", Arc::clone(&ours))).chain(strangers.iter().map(|x| strategy_agent("stranger", Arc::clone(x)))).collect();
    let opponents: Vec<Shared> = std::iter::once(shared(&taken_for)).chain(strangers).collect();
    let config = SessionConfig { hands: number("hands", "300") as u32, threads: number("threads", "4") as usize, first: number("first", "0"), ..SessionConfig::new(seed, number("sessions", "20")) };
    let bb = config.big_blind as f64;
    for who in get("who", "shut:trap-all:0").split(',') {
        let from = std::time::Instant::now();
        let parts: Vec<&str> = who.split(':').collect();
        let (open, worth, floor) = (parts[0] == "open", parts[2].parse::<f64>().expect("M: a number"), parts.get(3) == Some(&"floor"));
        assert!(open || parts[0] == "shut", "--who: open or shut");
        assert_ne!(parts[1], "wide-h", "nobody plays that one");
        let setup = Lbr6Setup::new(attackers::attacker(parts[1]).expect("--who: a setting"), opponents.clone(), Some(shared(&taken_for)));
        let (file, costs) = (Arc::clone(&taken_for), Arc::<Mutex<HashMap<(u64, u32), f64>>>::default());
        let (his_salt, kept) = (args.get("guess").map_or(salt, |x| x.parse().expect("--guess: a number")), Arc::clone(&costs));
        let him = Agent::new(who, move || {
            Box::new(Filler { setup: setup.clone(), file: Arc::clone(&file), salt: his_salt, worth, open, floor, core: None, seen: 0, pending: 0.0, cost: 0.0, costs: Arc::clone(&kept), session: 0, hand: 0 })
        });
        let rows: Mutex<Vec<(u64, u64, String, [f64; 5])>> = Mutex::default();
        let seen = |x: SessionSeen<'_>| {
            let chair = |id: u32| x.ids.iter().position(|&y| y == id).expect("everybody sits somewhere");
            let (us, theirs, end) = (chair(0), chair(1), &x.hand.state);
            let shown = !end.is_folded(us) && (0..6).any(|p| p != us && !end.is_folded(p));
            let (all, clean, after) = if shown { paid(end, us, theirs, ours.file(), salt) } else { (0.0, 0.0, 0) };
            let cost = costs.lock().expect("no thread has died").get(&(x.session, x.number as u32)).copied().unwrap_or(f64::NAN);
            let next = x.hand.payouts[theirs] as f64 / bb;
            let line = format!("{},{},{},{:.3},{},{all:.4},{clean:.4},{cost:.3},{after},{next:.2}\n", x.session, x.number, (us + 6 - end.button()) % 6, x.won / bb, shown as u8);
            rows.lock().expect("no thread has died").push((x.session, x.number, line, [x.won / bb, all, clean, cost, next]));
        };
        let told = play_sessions(&config, &[him], &|_| table.clone(), &seen).expect("a table");
        assert!(told.iter().all(|x| x.illegal == [0]), "an illegal move");
        let mut rows = rows.into_inner().expect("no thread has died");
        rows.sort_by_key(|x| (x.0, x.1));
        let text: String = rows.iter().map(|x| x.2.as_str()).collect();
        std::fs::write(format!("{}/{}.csv", get("to", "."), who.replace(':', "_")), format!("session,hand,seat,won,shown,all,clean,cost,after,next\n{text}")).expect("the hands are written");
        let mean = |k: usize| rows.iter().map(|x| x.3[k]).sum::<f64>() / rows.len() as f64;
        println!("{who}: won {:+.3} a hand, booked {:+.3}, after our fold {:+.3}, given up {:.3}, our chair {:+.3}, {:.0} s", mean(0), mean(1), mean(2), mean(3), mean(4), from.elapsed().as_secs_f64());
    }
}
