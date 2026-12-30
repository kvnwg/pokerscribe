//! One council at a table of real weak players, and somebody who fakes weakness beside them. The label's own case: a bot that
//! sits alone. The gate opens there with more players still in than among five councils, so a strike may win more from it.
//!
//! First a session at the table, in which the faker limps at every chance. Then LBR6 fcpa6 strikes on the same deals at the
//! council and at our file in its seat. The council's notes stand still: on the faker as they were when its gate first opened
//! to them, after five hands at the earliest, and on the four others as they were after `--wait` hands. So it knows the
//! table better than it would at that moment, which is the best case for a strike. LBR6 reads all five of them exactly.
//!
//! ```text
//! lone --file 'FILE?tables=DIR&map=1' --council 'salt=1&home=seat' --kind formula|amateur|learned --tables N --seed N --strikes N
//!      [--sessions 8] [--first 0] [--deals 600] [--wait 100] [--settings fcpa6,trap6] [--books SALT] [--threads 4] [--his FILE2] [--plain FILE] [--odds FILE] --out FILE
//!      [--strangers 'FILE;FILE;FILE;FILE'] [--names today,trim] [--more 0] [--how limps:1] [--after 5] [--every FILE] [--sample N] [--notes first]
//! lone --one FILE2 [--settings fcpa6,off6] ... --out FILE
//! ```
//!
//! With `--settings` in the first form these attackers strike in turn, and the row starts with their name. Without it fcpa6 does, as ever.
//!
//! `--his 'FILE2?tables=DIR2&map=1'`: the attacker doesn't have our file. He takes the council for one on this file, with the notes that it would have (a council on it listens in
//! our council's chair), takes our file for his, and plays his own before the flop. He still knows the four weak players exactly.
//!
//! `--seed`: the cards of the first part, `--strikes`: LBR6's deals. One line a deal: what LBR6 won in its six hands from the
//! table with the council and from the table with our file, in big blinds, all-in equity.
//!
//! `--books SALT`: what the attacker is booked during the strike by the council's account, and by the same account at our file in its chair: `OUT.books`, a line an attacker and
//! session: attacker, session, blinds a hand with the council, and with our file. The figures in FILE stay the same.
//!
//! `--plain FILE`: what the attackers win from the table with our file, taken from an earlier `--out` with the same attackers, sessions and deals (another council's), in place of being
//! dealt again; the same for the bookings, if `--books` is asked for. `--odds FILE`: how sure the council was of each of the others when the strike began, a line a session: session, hands
//! of the faker, and the logarithm of the odds of the faker (after these hands) and of the four others (after `--wait`).
//!
//! `--strangers`: four strong strangers in place of the weak players, plain files with their own cards (`X?tables=DIR&map=1`), whom the attacker knows exactly too
//! (`docs/research/runs/council/alone/among_strangers/README.md`). `--council 'A;B' --names a,b`: several councils one after the other on the same deals; WAY in `--out` becomes the name, and
//! the table with our file is played once. Beside strangers a council's `rise=` counts for when it is open, too.
//! `--more N`: N more deals a session at the table with our file only, so that who is best there is known better than the strikes need: WAY is `more`, a line an attacker and deal.
//!
//! `--how HOW`: how the faker acts weak in the first part (`players::How`), `limps:1` as ever. `--every FILE`: how sure the council was of him after each hand of the first part, a line a
//! session and count of hands: session, hands, the logarithm of the odds; WAY in it becomes the name. `--after N`: he strikes after N hands at the earliest, five as ever: a longer mask.
//!
//! `--sample N`: he has only N of the hands in mind that our chair may hold, drawn anew for every hand, with the council and with our file there alike. For a council that takes long to answer,
//! such as one that plans ahead: he asks it for every hand that he has in mind. He strikes a little worse for it, so the same N goes with whatever it is held against.
//! `--notes first`: the first council's notes go for all of them, for councils that differ in how they move and not in what they write down. The first part is played once.
//! `--stack 200`: everybody has 200 big blinds, in the first part and in the strike (100 without it; `docs/research/runs/stack_sizes/README.md`, "How much to bring").
//!
//! `--one FILE2`: a plain file on the same card groups sits there in place of the council, in every hand, and nobody has notes. It goes into the same column,
//! after the name of the attacker (`docs/research/runs/council/two_files/PLAN.md`, line e).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, MatchConfig, Player, SessionConfig};
use council::agent::{agent, heard, Council, Listener, Named};
use council::notes::Notes;
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::player::Shared;
use lbr6::{Lbr6Config, Lbr6Match, Lbr6Setup, Opponent};
use nlhe::{Action, Card};

#[path = "players/mod.rs"]
#[allow(dead_code)]
mod players;
#[path = "players/attackers.rs"]
mod attackers;
#[path = "players/clerk.rs"]
mod clerk;
#[path = "players/ear.rs"]
mod ear;
#[path = "players/seeds.rs"]
mod seeds;
#[path = "players/steady.rs"]
mod steady;
use attackers::attacker;
use players::{Acts, How};
use steady::weak;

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

/// What an attacker wins on each deal, in its six hands, from `first`, whom it takes for `taken_for`, and the four others. Before the flop it plays `play`. With `books`, a salt and our file:
/// also what it is booked a hand.
#[allow(clippy::too_many_arguments)]
fn strike(config: &Lbr6Config, first: &Shared, taken_for: &Shared, weak: &[Shared], play: &Shared, seed: u64, from: u64, deals: u64, stack: u32, threads: usize, books: Option<(u64, &Arc<Council>)>, sample: Option<usize>) -> (Vec<f64>, f64) {
    let with = |first: &Shared| -> Vec<Shared> { std::iter::once(first).chain(weak).cloned().collect() };
    let setup = Lbr6Setup::new(config.clone(), with(taken_for), Some(Arc::clone(play)));
    let setup = match sample {
        Some(hands) => setup.with_sample(0, hands),
        None => setup,
    };
    let mut opponents: Vec<Opponent> = with(first).into_iter().enumerate().map(|(k, x)| Opponent::new(format!("place {}", k + 1), x)).collect();
    let booked: Arc<Mutex<Vec<f64>>> = Arc::default();
    if let Some((salt, plain)) = books {
        clerk::seat(&mut opponents[0], first, plain, salt, &booked);
    }
    let mut arena = MatchConfig::new(&[0; 6], deals, seed).with_block(2).with_first_deal(from);
    (arena.threads, arena.stack) = (threads, stack);
    let (_, scores, _) = lbr6::run(&setup, &opponents, None, &Lbr6Match { arena, a6: false, by_line: false }).expect("a match");
    (scores.iter().map(|x| x.plain / 100.0).collect(), if books.is_some() { clerk::sums(&booked).1 } else { 0.0 })
}

/// The first of the deals of `--more`: far behind those of the strikes.
const MORE: u64 = 10_000_000;

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, strikes, tables) = (number("seed", "0"), number("strikes", "0"), number("tables", "0"));
    assert!([seed, strikes].iter().all(|&x| seeds::ours(x)), "--seed, --strikes: two of the council's");
    assert!((1_316_601..=1_316_700).contains(&tables) || args.contains_key("strangers"), "--tables: a tuning seed");
    // Four strong strangers in place of the weak ones, or one of the exam's kinds.
    let mut opened: HashMap<&str, Arc<Council>> = HashMap::new();
    let strangers: Vec<Arc<Council>> = get("strangers", "").split(';').filter(|x| !x.is_empty()).map(|x| Arc::clone(opened.entry(x).or_insert_with(|| {
        let name = format!("{x}{}salt=1&home=seat&kinds=none&notes=off&gate=off", if x.contains('?') { '&' } else { '?' });
        Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")))
    }))).collect();
    let kind = if strangers.is_empty() { exam::Kind::named(get("kind", "")).expect("--kind: one of the exam's") } else { exam::Kind::Formula };
    assert!(strangers.is_empty() || strangers.len() == 4 && !args.contains_key("one"), "--strangers: four files, and no --one");
    let (sessions, first, deals) = (number("sessions", "8"), number("first", "0"), number("deals", "600"));
    let (wait, threads) = (number("wait", "100") as u32, number("threads", "4") as usize);
    let stack = 100 * number("stack", "100") as u32;
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let open = |options: &str| {
        let name = format!("{}{sep}{options}", get("file", ""));
        Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")))
    };
    if let Some(path) = args.get("one") {
        let options = get("file", "").split_once('?').map_or(String::new(), |x| format!("{}&", x.1));
        let name = format!("{path}?{options}kinds=none&notes=off&gate=off");
        let second: Shared = Arc::new(File(Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")))));
        let ours: Shared = Arc::new(File(open("kinds=none&notes=off&gate=off")));
        let mut text = "attacker,session,deal,with_second,with_file\n".to_string();
        for settings in get("settings", "fcpa6,off6").split(',') {
            let config = attacker(settings).unwrap_or_else(|| panic!("--settings: {settings}"));
            for session in first..first + sessions {
                let weak = weak(exam::table(kind, tables, session).expect("a tuning seed"), tables, session);
                let match_of = |x: &Shared| strike(&config, x, x, &weak, &ours, strikes, session * deals, deals, stack, threads, None, None).0;
                for (k, (a, b)) in match_of(&second).iter().zip(&match_of(&ours)).enumerate() {
                    text += &format!("{settings},{session},{},{a:.4},{b:.4}\n", session * deals + k as u64);
                }
            }
        }
        std::fs::write(get("out", "lone.csv"), text).expect("the deals are written");
        return;
    }
    let plain = agent("plain", open("kinds=none&notes=off&gate=off"));
    let from = std::time::Instant::now();
    let after = number("after", "5") as u32;
    assert!((1..=wait).contains(&after), "--after: at most --wait");
    let how = How::named(get("how", "limps:1")).expect("--how: one of the ways").0;
    // What the attackers win from the table with our file, and what they are booked there: the same for every council, unless somebody is taken for ours who isn't.
    let mut at_file: HashMap<(String, u64), (Vec<f64>, f64)> = HashMap::new();
    let sample = args.get("sample").map(|x| x.parse::<usize>().expect("--sample: a number of hands"));
    let ways: Vec<&str> = get("names", "").split(',').collect();
    let councils: Vec<&str> = get("council", "").split(';').collect();
    assert_eq!(ways.len(), councils.len(), "--names: one for each council");
    type Told = Arc<Mutex<HashMap<(u64, u32), Vec<Option<Notes>>>>>;
    let mut of_the_first: Option<(Told, Told)> = None;
    for (way, words) in ways.into_iter().zip(councils) {
        let out = get("out", "lone.csv").replace("WAY", way);
        let council = open(words);
        // Beside weak players the gate stands still here, as in every strike before 30 December 2026.
        let rise = if strangers.is_empty() { 0.0 } else { council.rise() };
        let line = |hands: u32| 19f64.ln() + rise * hands as f64;

        // The council's notes on everybody after each hand.
        let (told, his_told): (Told, Told) = of_the_first.clone().unwrap_or_default();
        let hear = |told: &Told| -> Listener {
            let told = Arc::clone(told);
            Arc::new(move |session: u64, hands: u32, _: u32, notes: &HashMap<u32, Notes>| {
                let all = (0..6).map(|about| notes.get(&about).cloned()).collect();
                told.lock().expect("no thread has died").insert((session, hands), all);
            })
        };
        // A council on the file that the attacker takes for ours, and what it would write down in our chair.
        let his = args.get("his").map(|x| Arc::new(Named::open_on_trial(&format!("{x}&{}", words)).unwrap_or_else(|e| panic!("--his: {e}"))));
        let config = SessionConfig { hands: wait, threads, first, stack, ..SessionConfig::new(seed, sessions) };
        let faker = {
            let plain = plain.clone();
            Agent::new("faker", move || Box::new(Acts::new(plain.player(), how, u32::MAX)) as Box<dyn Player>)
        };
        let read_by: Vec<Shared> = strangers.iter().map(|x| Arc::new(File(Arc::clone(x))) as Shared).collect();
        let table = |session: u64| -> Vec<Agent> {
            if !read_by.is_empty() {
                return read_by.iter().map(|x| lbr6::agent::strategy_agent("stranger", Arc::clone(x))).collect();
            }
            exam::table(kind, tables, session).expect("a tuning seed").into_iter().take(4).collect()
        };
        let mut heard_by = heard("council", Arc::clone(&council), Some(hear(&told)));
        if let Some(his) = &his {
            heard_by = ear::with_ear(heard_by, heard("his", Arc::clone(his), Some(hear(&his_told))));
        }
        let others = |session: u64| [vec![heard_by.clone()], table(session)].concat();
        if of_the_first.is_none() {
            play_sessions(&config, &[faker], &others, &|_| {}).expect("a table");
        }
        if get("notes", "own") == "first" {
            of_the_first = Some((Arc::clone(&told), Arc::clone(&his_told)));
        }
        let (told, his_told) = (told.lock().expect("no thread has died"), his_told.lock().expect("no thread has died"));

        let sure = |notes: &Option<Notes>| {
            let kinds = council.library().len();
            notes.as_ref().map_or(f64::NEG_INFINITY, |x| ((0..kinds).map(|kind| x.odds(kind)).sum::<f64>() / kinds as f64).ln())
        };
        let file: Shared = Arc::new(File(Arc::clone(&council)));
        let his_file: Shared = his.as_ref().map_or_else(|| Arc::clone(&file), |x| Arc::new(File(Arc::clone(x))));
        let named = args.contains_key("settings");
        let read = |path: String| std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("--plain: {path}: {e}"));
        let before: Option<HashMap<(String, u64), f64>> = args.get("plain").map(|path| {
            assert!(named, "--plain: with --settings");
            let row = |x: &str| {
                let x: Vec<&str> = x.split(',').collect();
                ((x[0].to_string(), x[2].parse().expect("a deal")), x[6].parse().expect("big blinds"))
            };
            read(path.to_string()).lines().skip(1).map(row).collect()
        });
        let its_books = args.get("plain").filter(|_| args.contains_key("books")).map(|path| read(path.replace(".csv", ".books")));
        let mut odds = String::new();
        let books = args.contains_key("books").then(|| number("books", "1"));
        let (council_of, mut booked) = (Arc::clone(&council), String::new());
        let mut text = format!("{}session,deal,hands,open,with_council,with_file\n", if named { "attacker," } else { "" });
        for session in first..first + sessions {
            let ready = |hands: &u32| sure(&told[&(session, *hands)][0]) >= line(*hands);
            let hands = (after..=wait).find(ready).unwrap_or(wait);
            let mut notes = told[&(session, wait)].clone();
            notes[0] = told[&(session, hands)][0].clone();
            let known = notes.iter().enumerate().filter(|x| x.0 != 1 && sure(x.1) >= line(if x.0 == 0 { hands } else { wait })).count();
            odds += &format!("{session} {hands}{}\n", notes.iter().enumerate().filter(|x| x.0 != 1).map(|(_, x)| format!(" {:.3}", sure(x))).collect::<String>());
            let weak = if read_by.is_empty() { weak(table(session), tables, session) } else { read_by.clone() };
            let reads = |council: &Arc<Council>, notes| -> Shared {
                let read = Readable::new(Arc::clone(council), Some(Frozen { place: 1, notes }));
                Arc::new(if sample.is_some() { read.only_asked() } else { read })
            };
            let council = reads(&council, notes);
            let taken_for: Shared = his.as_ref().map_or_else(|| Arc::clone(&council), |his| {
                let mut notes = his_told[&(session, wait)].clone();
                notes[0] = his_told[&(session, hands)][0].clone();
                reads(his, notes)
            });
            for settings in get("settings", "fcpa6").split(',') {
                let config = attacker(settings).unwrap_or_else(|| panic!("--settings: {settings}"));
                let strike = |first: &Shared, taken_for: &Shared| strike(&config, first, taken_for, &weak, &his_file, strikes, session * deals, deals, stack, threads, books.map(|salt| (salt, &council_of)), sample);
                let (with, more) = strike(&council, &taken_for);
                let (plain, usual) = match &before {
                    None => at_file.entry((settings.to_string(), session)).or_insert_with(|| strike(&file, &his_file)).clone(),
                    Some(rows) => {
                        let of = |k: u64| *rows.get(&(settings.to_string(), session * deals + k)).unwrap_or_else(|| panic!("--plain: no deal {} of {settings}", session * deals + k));
                        let usual = its_books.as_ref().map_or(0.0, |x| x.lines().find_map(|x| x.strip_prefix(&format!("{settings} {session} "))?.split(' ').nth(1)?.parse().ok()).expect("--plain: its bookings"));
                        ((0..with.len() as u64).map(of).collect(), usual)
                    }
                };
                if books.is_some() {
                    booked += &format!("{settings} {session} {more:.6} {usual:.6}\n");
                }
                let who = if named { format!("{settings},") } else { String::new() };
                for (k, (a, b)) in with.iter().zip(&plain).enumerate() {
                    text += &format!("{who}{session},{},{},{known},{a:.4},{b:.4}\n", session * deals + k as u64, hands);
                }
                let less: Vec<f64> = with.iter().zip(&plain).map(|(a, b)| (a - b) / 6.0).collect();
                let mean = |x: &[f64]| x.iter().sum::<f64>() / x.len() as f64;
                let error = (less.iter().map(|x| (x - mean(&less)).powi(2)).sum::<f64>() / less.len() as f64 / (less.len() - 1) as f64).sqrt();
                println!("{way} {} {session}: after {hands} hands the gate is open to {known} of 5; {settings} wins {:+.3} a hand from the table with our file, {:+.3} ± {error:.3} more with the council; {:.0} s",
                    if read_by.is_empty() { format!("{kind:?}") } else { "strangers".into() }, mean(&plain) / 6.0, mean(&less), from.elapsed().as_secs_f64());
            }
        }
        if books.is_some() {
            std::fs::write(out.replace(".csv", ".books"), booked).expect("the bookings are written");
        }
        if let Some(path) = args.get("every") {
            let told = &told;
            let lines: String = (first..first + sessions).flat_map(|s| (1..=wait).map(move |h| (s, h))).map(|(s, h)| format!("{s} {h} {:.3}\n", sure(&told[&(s, h)][0]))).collect();
            std::fs::write(path.replace("WAY", way), lines).expect("the odds are written");
        }
        if let Some(path) = args.get("odds") {
            std::fs::write(path.replace("WAY", way), odds).expect("the odds are written");
        }
        std::fs::write(out, text).expect("the deals are written");
    }
    let more = number("more", "0");
    if more > 0 {
        assert!(!strangers.is_empty(), "--more: with --strangers");
        let file: Shared = Arc::new(File(open(get("council", "").split(';').next().expect("a council"))));
        let table: Vec<Shared> = strangers.iter().map(|x| Arc::new(File(Arc::clone(x))) as Shared).collect();
        let mut text = "attacker,session,deal,with_file\n".to_string();
        for session in first..first + sessions {
            for settings in get("settings", "fcpa6").split(',') {
                let config = attacker(settings).unwrap_or_else(|| panic!("--settings: {settings}"));
                let from = MORE + session * more;
                for (k, x) in strike(&config, &file, &file, &table, &file, strikes, from, more, stack, threads, None, None).0.iter().enumerate() {
                    text += &format!("{settings},{session},{},{x:.4}\n", from + k as u64);
                }
            }
        }
        std::fs::write(get("out", "lone.csv").replace("WAY", "more"), text).expect("the deals are written");
    }
}
