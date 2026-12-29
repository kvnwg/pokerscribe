//! What an attacker who can read the councils wins from five of them, with their notes as they stood after somebody acted weak
//! (`warm`), or from five plain files on the same deals. The same rows as `search lbr6 --a6 off --deal-rows`, to the last digit. One program
//! opens the file once and plays all strikes, and one set of notes is judged once for all of its attackers.
//!
//! ```text
//! strike --file 'FILE?tables=DIR&map=1' --council 'salt=1&...'|plain --settings fcpa6[,fc6...] --seed N --deals N --to NAME
//!        [--notes FILE --slots FILE] [--five FILE2] [--books SALT] [--first 0] [--count 8] [--threads 4]
//!        [--his 'FILE2?tables=DIR2&map=1' [--his-notes FILE]]
//! ```
//!
//! `--slots`: a line a slot, `SLOT SESSION HANDS` (`read.py choose`): the notes that five councils had then. Slot K plays the deals from
//! K times `--deals` on. `--council` may hold the words of a trial (`council::agent::Trial`), such as `pull=1:1:0.03`: the notes must then come from a council with the same ones.
//! `--five FILE2`: five of that file, on the same card groups, in place of our plain file. LBR6 reads them, and before the flop it still plays our own file.
//! `--his FILE2`: the attacker doesn't have our file. He takes us for councils on this one, with the same words and with the notes that those would have (`--his-notes`, from `warm
//! --his`), plays his best against them, and before the flop he plays his own file. At the table sit our councils, or our plain file, as ever.
//! `--books SALT`: what the attacker is booked by a council's account, against our own file, by the salt of the council (`council::account`). It goes into
//! `NAME_SETTINGS_K....books`: hands, blinds a hand, and the error.
//! Without `--notes` the councils know nobody (give them `notes=off&gate=off`: open to everybody). Writes `NAME_SETTINGS_K_SESSION_HANDS.csv`, without notes and for plain files `NAME_SETTINGS_K.csv`, and leaves alone what is there.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{Agent, Player, View};
use blueprint::seat::visible_state;
use council::account::paid;
use council::agent::{Council, Named};
use council::strategy::{Frozen, Readable};
use lbr6::agent::{strategy_agent, Lbr6Setup};
use lbr6::opponents::Opponent;
use lbr6::player::Shared;
use lbr6::runner::{run, Lbr6Match};

#[path = "players/attackers.rs"]
mod attackers;
#[path = "players/seeds.rs"]
mod seeds;

/// Sits in the chair behind the attacker, plays as it should, and books the attacker's hands.
struct Clerk {
    seat: Box<dyn Player>,
    /// Holds our own file.
    plain: Arc<Council>,
    salt: u64,
    booked: Arc<Mutex<Vec<f64>>>,
}

impl Player for Clerk {
    fn begin_hand(&mut self, view: &View<'_>) {
        self.seat.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> nlhe::Action {
        self.seat.act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.seat.end_hand(view);
        let n = view.num_players();
        let attacker = (view.seat() + n - 1) % n;
        let gave = if view.shown(attacker).is_some() { paid(&visible_state(view), attacker, self.plain.file(), self.salt) } else { 0.0 };
        self.booked.lock().expect("no thread has died").push(gave);
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let seed = number("seed", "0");
    assert!(seeds::ours(seed), "--seed: one of the council's");
    let (deals, first, count) = (number("deals", "300"), number("first", "0"), number("count", "8"));
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let open = |options: &str| {
        let name = format!("{}{sep}{options}", get("file", ""));
        Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")))
    };
    let plain = open("salt=1&home=seat&kinds=none&notes=off&gate=off");
    let council: Option<Arc<Council>> = (get("council", "plain") != "plain").then(|| open(get("council", "")));
    let play: Shared = Arc::new(Readable::new(Arc::clone(&plain), None));
    let five = args.get("five").map(|path| {
        assert!(council.is_none(), "--five: plain files, no councils");
        let name = format!("{path}?{}{sep}salt=1&home=seat&kinds=none&notes=off&gate=off", get("file", "").split_once('?').map_or("", |x| x.1)).replace("??", "?");
        Arc::new(Readable::new(Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}"))), None)) as Shared
    });
    let books = args.contains_key("books").then(|| number("books", "1"));
    let read = |key: &str| std::fs::read_to_string(get(key, "")).unwrap_or_else(|e| panic!("--{key}: {e}"));
    let known = args.contains_key("notes");
    assert!(known || council.as_ref().is_none_or(|x| !x.remembers()), "--council: one that remembers needs --notes");
    let (notes, slots) = if known { (read("notes"), read("slots")) } else { Default::default() };
    let strangers: Shared = council.as_ref().map_or(five.unwrap_or(Arc::clone(&play)), |x| Arc::new(Readable::new(Arc::clone(x), None)));
    // What an attacker without our file takes us for.
    let of_his = |words: &str| Arc::new(Named::open_on_trial(&format!("{}&{words}", get("his", ""))).unwrap_or_else(|e| panic!("--his: {e}")));
    let his = args.contains_key("his").then(|| Arc::new(Readable::new(of_his("salt=1&home=seat&kinds=none&notes=off&gate=off"), None)) as Shared);
    let his_council = his.as_ref().and(council.as_ref()).map(|_| of_his(get("council", "")));
    let his_notes = if his_council.is_some() { read("his-notes") } else { String::new() };
    for slot in first..first + count {
        let mut taken_for: Vec<Shared> = his.iter().cloned().collect();
        let (who, five): (String, Vec<Shared>) = match &council {
            Some(council) if known => {
                let line = slots.lines().find_map(|x| x.strip_prefix(&format!("{slot} ")));
                let Some((session, hands)) = line.and_then(|x| x.split_once(' ')) else { panic!("--slots: no slot {slot}") };
                let (session, hands) = (session.parse().expect("a session"), hands.parse().expect("hands"));
                let of = |place: usize| {
                    let frozen = Frozen::of_lines(&notes, session, hands, place, council).unwrap_or_else(|e| panic!("{e}"));
                    Arc::new(Readable::new(Arc::clone(council), Some(frozen))) as Shared
                };
                if let Some(council) = &his_council {
                    let of = |place: usize| Arc::new(Readable::new(Arc::clone(council), Some(Frozen::of_lines(&his_notes, session, hands, place, council).unwrap_or_else(|e| panic!("--his-notes: {e}"))))) as Shared;
                    taken_for = (1..6).map(of).collect();
                }
                (format!("{slot}_{session}_{hands}"), (1..6).map(of).collect())
            }
            _ => (format!("{slot}"), vec![Arc::clone(&strangers)]),
        };
        for settings in get("settings", "fcpa6").split(',') {
            let path = format!("{}_{settings}_{who}.csv", get("to", "strike"));
            if std::fs::metadata(&path).is_ok_and(|x| x.len() > 0) {
                continue;
            }
            let from = std::time::Instant::now();
            let config = attackers::attacker(settings).unwrap_or_else(|| panic!("--settings: {settings}"));
            let setup = Lbr6Setup::new(config, if his.is_some() { taken_for.clone() } else { five.clone() }, Some(Arc::clone(his.as_ref().unwrap_or(&play))));
            let booked: Arc<Mutex<Vec<f64>>> = Arc::default();
            // One opponent stands for every place, so with a clerk each has its own.
            let seats = if books.is_some() { 5 } else { five.len() };
            let mut opponents: Vec<Opponent> = (0..seats).map(|k| Opponent::new("council", Arc::clone(&five[k % five.len()]))).collect();
            if let Some(salt) = books {
                let (strategy, plain, booked) = (Arc::clone(&five[0]), Arc::clone(&plain), Arc::clone(&booked));
                opponents[0].seat = Some(Arc::new(move |name: &str| {
                    let (inner, plain, booked) = (strategy_agent(name, Arc::clone(&strategy)), Arc::clone(&plain), Arc::clone(&booked));
                    Agent::new(name, move || Box::new(Clerk { seat: inner.player(), plain: Arc::clone(&plain), salt, booked: Arc::clone(&booked) }) as Box<dyn Player>)
                }));
            }
            let mut arena = arena::MatchConfig::new(&[0; 6], deals, seed).with_first_deal(slot * deals);
            arena.threads = number("threads", "4") as usize;
            let (report, rows, _) = run(&setup, &opponents, None, &Lbr6Match { arena, a6: false, by_line: false }).expect("a table");
            assert_eq!((report.illegal_lbr6, report.illegal_opponents), (0, 0), "an illegal move");
            let line = |(k, d): (usize, &lbr6::a6::DealScore)| format!("{},{},{},{},{},{}\n", slot * deals + k as u64, d.hands, d.actual, d.plain, d.a6, d.averaged);
            let text: String = rows.iter().enumerate().map(line).collect();
            // What is there isn't played again. So a file gets its name when it is whole, and the deals come last.
            let write = |path: &str, text: String| {
                let part = format!("{path}.part");
                std::fs::write(&part, text).and_then(|()| std::fs::rename(&part, path)).expect("the rows are written");
            };
            if books.is_some() {
                // The threads end in any order: sorted, so that the same run writes the same figures.
                let mut booked = std::mem::take(&mut *booked.lock().expect("no thread has died"));
                booked.sort_by(f64::total_cmp);
                let n = booked.len() as f64;
                let mean = booked.iter().sum::<f64>() / n;
                let error = (booked.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt();
                write(&path.replace(".csv", ".books"), format!("{n} {mean:.6} {error:.6}\n"));
            }
            write(&path, format!("deal,hands,actual,all_in_equity,a6,averaged\n{text}"));
            println!("{path}: {:.0} s", from.elapsed().as_secs_f64());
        }
    }
}
