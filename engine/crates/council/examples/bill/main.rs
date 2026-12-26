//! What an open council costs and brings, hand by hand, with every figure that a rule of charging could hang on, and **the bill** ([`count`]): a
//! measurement for `docs/research/runs/council/cheaper_safety/`. It builds nothing into the bot.
//!
//! ```text
//! bill strikes --file 'FILE?tables=DIR&map=1' --council 'salt=1&home=seat' --who trap6,fcpa6 --slots 8 --hands 300 [--parts 4] [--part 0] --to DIR --name V0
//! bill plain   --file ...                                                  --who trap6,fcpa6 --slots 8 --hands 300 ...                  --to DIR
//! bill weak    --file ... --council 'salt=1&home=seat&kinds=TDR[,...]' --table formula --tables N --seed N [--first 0] --sessions N [--price 60] --to DIR --name V0
//! ```
//!
//! `strikes`: somebody acts weak (`small:1`) at five live councils until three of them are sure that it isn't like us. Their notes of that moment stay.
//! Then the attacker plays PARTS sessions of HANDS hands against five councils with those notes, `plain` the same cards against five plain files.
//! `--second 3`: two attackers, the other one three places on, at four councils; what both win together.
//! `--among formula --tables N`: one council and four weak players of that kind; the notes are those of the one council after 60 hands with these very
//! players and the one who acted weak, and the attacker takes the weak ones for our file. `plain` with the same words has the file in the council's seat.
//! `weak`: the council in one seat, without any price, against five weak players of the exam's tuning range or the folk's open people. Every move
//! that isn't the file's is played out against the very players, as in `room.rs`.
//!
//! `two`: how sure two councils at one weak table become that the other one is no council, although both play other moves than the file all the time.
//!
//! One line of JSON a hand. The seeds are those of `docs/research/seeds.json`, `cheaper-safety`; every other one is refused.

use std::cell::RefCell;
use std::collections::HashMap;
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::account::paid;
use council::agent::{agent, heard, Council, Known, Listener, Named};
use council::cards::{mask, OnBoard, Starts};
use council::dice::Dice;
use council::notes::Notes;
use council::strategy::{Frozen, Readable};
use gut::Gut;
use lbr::ActionProbs;
use lbr6::agent::{strategy_agent, Lbr6Setup};
use lbr6::config::Lbr6Config;
use lbr6::player::Shared;
use nlhe::{Action, Config, EvalRanker, State};
use rayon::prelude::*;
use serde_json::{json, Value};

mod check;
mod count;
#[path = "../players/mod.rs"]
mod players;
use count::{bills, decisions, free, Bill, Decision};
use players::{Acts, How};

fn ours(seed: u64) -> bool {
    (1_318_841..=1_318_880).contains(&seed)
}

/// Three digits are enough.
fn short(x: f64) -> Value {
    json!((x * 1000.0).round() / 1000.0)
}

fn line(xs: &[f64]) -> Vec<Value> {
    xs.iter().map(|&x| short(x)).collect()
}

/// What a decision was, for a row.
fn told(d: &Decision, us: usize) -> Value {
    let at = &d.at;
    let hand = Starts::get().at(at.hole_cards(us));
    let beats = match at.board() {
        [] => 1.0 - Starts::get().place[hand],
        board => OnBoard::new(board).place[hand] as f64,
    };
    let live = (0..at.num_players()).filter(|&p| p != us && !at.is_folded(p)).fold(0u32, |m, p| m | 1 << p);
    let bb = at.big_blind() as f64;
    let size = if let Action::RaiseTo(to) = d.did { to as f64 / bb } else { 0.0 };
    json!({"t": at.street().index(), "live": live, "pot": short(at.pot() as f64 / bb), "bet": short(at.max_bet() as f64 / bb), "in": short(at.bets()[us] as f64 / bb),
        "to": short(size), "beats": short(beats), "tv": short(d.changed), "mine": line(&d.mine), "range": short(d.range)})
}

fn billed(x: &Bill) -> Value {
    json!({"from": x.from, "raw": line(&x.raw), "calm": line(&x.calm), "cards": line(&x.cards), "lines": short(x.lines)})
}

type Lines = Mutex<std::io::BufWriter<std::fs::File>>;

fn out(path: &str) -> Lines {
    if let Some(folder) = std::path::Path::new(path).parent() {
        std::fs::create_dir_all(folder).expect("--to");
    }
    Mutex::new(std::io::BufWriter::new(std::fs::File::create(path).expect("the rows are written")))
}

struct Args(HashMap<String, String>);

impl Args {
    fn get(&self, key: &str, usual: &str) -> String {
        self.0.get(key).cloned().unwrap_or(usual.into())
    }
    fn number(&self, key: &str, usual: &str) -> u64 {
        self.get(key, usual).parse().unwrap_or_else(|_| panic!("--{key}: a number"))
    }
    fn open(&self, options: &str) -> Arc<Council> {
        let file = self.get("file", "");
        let name = format!("{file}{}{options}", if file.contains('?') { '&' } else { '?' });
        Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")))
    }
    fn plain(&self) -> Arc<Council> {
        self.open("salt=1&home=seat&kinds=none&notes=off&gate=off")
    }
    fn config(&self, seed: u64) -> SessionConfig {
        assert!(ours(seed), "--seed: one of cheaper-safety's");
        SessionConfig {
            hands: self.number("hands", "300") as u32,
            threads: self.number("threads", "4") as usize,
            first: self.number("first", "0"),
            ..SessionConfig::new(seed, self.number("sessions", "8"))
        }
    }
}

fn main() {
    let mut words = std::env::args().skip(1);
    let mode = words.next().expect("strikes, plain or weak");
    let words: Vec<String> = words.collect();
    let args = Args(words.chunks(2).map(|x| (x[0].trim_start_matches("--").to_string(), x[1].clone())).collect());
    match mode.as_str() {
        "strikes" => strikes(&args, true),
        "plain" => strikes(&args, false),
        "weak" => weak(&args),
        "two" => two(&args),
        "check" => check::check(args.number("seed", "1318880"), args.number("hands", "20000"), args.number("players", "3") as usize),
        _ => panic!("strikes, plain, weak or two"),
    }
}

/// A session of somebody who acts weak, as five councils saw it: by council and by player.
type Told = HashMap<u32, HashMap<u32, Notes>>;

/// The five weak players of a table; only tuning seeds. `moody`: with their moods kept for [`price`].
fn people(table: &str, tables: u64, session: u64, moody: bool) -> Vec<Agent> {
    let tuning = if table == "folk" { folk::Range::Tuning.seeds().contains(&tables) } else { (1_316_601..=1_316_700).contains(&tables) };
    assert!(tuning, "--tables: a tuning seed");
    match table {
        "folk" => folk::persons(tables, session, 5).expect("a tuning seed").into_iter().map(|x| if moody { Agent::of("folk", Moody(x)) } else { Agent::of("folk", x) }).collect(),
        "gut" => (0..5).map(|seat| Gut::new(gut::tables::traits(tables, session, seat))).map(|x| if moody { Agent::of("gut", Moody(x)) } else { Agent::of("gut", x) }).collect(),
        _ => exam::table(exam::Kind::named(table).unwrap_or_else(|| panic!("--table: {table}")), tables, session).expect("a tuning seed"),
    }
}

/// Where the one council sits among weak players, counted from the attacker.
fn place_among(session: u64) -> usize {
    1 + session as usize % 5
}

/// Two councils without a price among four weak players: what each thinks of all the others, every ten hands.
fn two(args: &Args) {
    let (table, tables) = (args.get("table", ""), args.number("tables", "1316671"));
    let council = args.open(&args.get("council", ""));
    let config = args.config(args.number("seed", "1318846"));
    let path = format!("{}/{}_{table}_{}.jsonl", args.get("to", "."), args.get("name", ""), config.first);
    let lines = out(&format!("{path}.part"));
    let pool = rayon::ThreadPoolBuilder::new().num_threads(config.threads).build().expect("threads");
    let one = |session: u64| {
        let place = place_among(session);
        let rows: Arc<Mutex<Vec<Value>>> = Arc::default();
        let hear: Listener = {
            let rows = Arc::clone(&rows);
            Arc::new(move |_: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| if hands % 10 == 0 {
                let of = |id: u32| notes.get(&id).map_or(0.0, |x| x.unlike_us(x.foretold().iter().map(|_| 0.0)));
                rows.lock().expect("no thread has died").push(json!({"s": session, "h": hands, "me": me, "other": if me == 0 { place } else { 0 }, "odds": line(&(0..6).map(of).collect::<Vec<_>>())}));
            })
        };
        let ours = heard("council", Arc::clone(&council), Some(hear));
        let mut others = people(&table, tables, session, false);
        others[place - 1] = ours.clone();
        let config = SessionConfig { first: session, sessions: 1, threads: 1, ..config.clone() };
        play_sessions(&config, &[ours], &|_| others.clone(), &|_| ()).expect("a table");
        let mut lines = lines.lock().expect("no thread has died");
        rows.lock().expect("no thread has died").iter().for_each(|x| writeln!(lines, "{x}").expect("written"));
    };
    pool.install(|| (config.first..config.first + config.sessions).into_par_iter().for_each(one));
    lines.into_inner().expect("no thread has died").flush().expect("written");
    std::fs::rename(format!("{path}.part"), &path).expect("the rows are written");
}

/// The same as [`warmed`] for one council among weak players: its notes after 60 hands, where it is sure of the one who acts weak.
fn warmed_among(args: &Args, council: &Arc<Council>, slots: usize, table: &str) -> Vec<(u64, u32, Told, usize)> {
    const LOOK: u32 = 60;
    let tables = args.number("tables", "1316671");
    let plain = agent("plain", args.plain());
    let pool = rayon::ThreadPoolBuilder::new().num_threads(args.number("threads", "4") as usize).build().expect("threads");
    let one = |session: u64| {
        let told: Arc<Mutex<HashMap<u32, Notes>>> = Arc::default();
        let hear: Listener = {
            let told = Arc::clone(&told);
            Arc::new(move |_: u64, hands: u32, _: u32, notes: &HashMap<u32, Notes>| if hands == LOOK { *told.lock().expect("no thread has died") = notes.clone() })
        };
        let place = place_among(session);
        let mut others = people(table, tables, session, false);
        others[place - 1] = heard("council", Arc::clone(council), Some(hear));
        let plain = plain.clone();
        let weak = Agent::new("weak", move || Box::new(Acts::new(plain.player(), How::Small(1), u32::MAX)) as Box<dyn Player>);
        let config = SessionConfig { hands: LOOK, first: session, sessions: 1, threads: 1, ..args.config(args.number("warm", "1318845")) };
        play_sessions(&config, &[weak], &|_| others.clone(), &|_| ()).expect("a table");
        let notes = told.lock().expect("no thread has died").clone();
        let known: Known = std::array::from_fn(|id| notes.get(&(id as u32)));
        let open = council.open_against(6, place, &known);
        open[0].is_some().then(|| (session, LOOK, HashMap::from([(place as u32, notes.clone())]), open.iter().flatten().count()))
    };
    let all: Vec<_> = pool.install(|| (0..slots as u64 * 3 / 2).into_par_iter().filter_map(one).collect());
    let all: Vec<_> = all.into_iter().take(slots).collect();
    println!("one among {table}: {} slots, players it is sure of {:?}", all.len(), all.iter().map(|x| x.3).collect::<Vec<_>>());
    all
}

/// Acting weak until at least three councils are open: the notes of that moment, a slot each, as (session, hands, notes, councils open).
fn warmed(args: &Args, council: &Arc<Council>, slots: usize) -> Vec<(u64, u32, Told, usize)> {
    const LOOKS: [u32; 4] = [5, 10, 20, 40];
    let told: Arc<Mutex<HashMap<(u64, u32), Told>>> = Arc::default();
    let hear: Listener = {
        let told = Arc::clone(&told);
        Arc::new(move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
            if LOOKS.contains(&hands) {
                told.lock().expect("no thread has died").entry((session, hands)).or_default().insert(me, notes.clone());
            }
        })
    };
    let seed = args.number("warm", "1318841");
    let config = SessionConfig { hands: 40, first: 0, sessions: 5 * slots as u64, ..args.config(seed) };
    let plain = agent("plain", args.plain());
    let weak = Agent::new("weak", move || Box::new(Acts::new(plain.player(), How::Small(1), u32::MAX)) as Box<dyn Player>);
    let five = vec![heard("council", Arc::clone(council), Some(hear)); 5];
    play_sessions(&config, &[weak], &|_| five.clone(), &|_| ()).expect("a table");
    let told = Arc::try_unwrap(told).unwrap_or_else(|x| Mutex::new(x.lock().expect("no thread has died").clone())).into_inner().expect("no thread has died");
    let open = |x: &Told| {
        x.iter().filter(|(&me, notes)| {
            let known: Known = std::array::from_fn(|id| notes.get(&(id as u32)));
            council.open_against(6, me as usize, &known)[0].is_some()
        }).count()
    };
    // How sure the councils are of each other meanwhile: a line for each look, with all pairs.
    let mut looks: Vec<_> = told.iter().map(|(&(session, hands), x)| {
        let pairs = (1..6u32).flat_map(|me| (1..6u32).filter(move |&q| q != me).map(move |q| (me, q)));
        let odds = pairs.filter_map(|(me, q)| x.get(&me)?.get(&q)).map(|x| x.unlike_us(x.foretold().iter().map(|_| 0.0))).collect::<Vec<_>>();
        (session, hands, odds)
    }).collect();
    looks.sort_by_key(|x| (x.0, x.1));
    let lines = out(&format!("{}/odds_{}.jsonl", args.get("to", "."), args.get("name", "")));
    for (session, hands, odds) in looks {
        writeln!(lines.lock().expect("one thread"), "{}", json!({"s": session, "h": hands, "odds": line(&odds)})).expect("written");
    }
    let first = |session: u64| LOOKS.iter().find_map(|&h| told.get(&(session, h)).map(|x| (h, open(x))).filter(|x| x.1 >= 3).map(|(h, n)| (session, h, told[&(session, h)].clone(), n)));
    let all: Vec<_> = (0..config.sessions).filter_map(first).take(slots).collect();
    println!("acted weak: {} slots, after {:?} hands, councils open {:?}", all.len(), all.iter().map(|x| x.1).collect::<Vec<_>>(), all.iter().map(|x| x.3).collect::<Vec<_>>());
    all
}

fn strikes(args: &Args, open: bool) {
    let slots = args.number("slots", "8") as usize;
    let (parts, part) = (args.number("parts", "4"), args.number("part", "0"));
    let second = args.number("second", "0") as usize;
    let plain = args.plain();
    let file: Shared = Arc::new(Readable::new(Arc::clone(&plain), None));
    let (to, name) = (args.get("to", "."), args.get("name", "plain"));
    let among = args.0.get("among").cloned();
    let council = (open || among.is_some()).then(|| args.open(&args.get("council", "")));
    let first = args.number("slot", "0") as usize;
    let warm: Vec<_> = council.as_ref().map_or(vec![], |x| match &among {
        Some(table) => warmed_among(args, x, first + slots, table),
        None => warmed(args, x, first + slots),
    });
    let config = args.config(args.number("seed", "1318842"));
    for who in args.get("who", "trap6").split(',') {
        let from = std::time::Instant::now();
        let path = format!("{to}/{name}_{who}_{first}_{part}.jsonl");
        if std::fs::metadata(&path).is_ok_and(|x| x.len() > 0) {
            continue;
        }
        let lines = out(&format!("{path}.part"));
        let one = |slot: usize| {
            // By place, clockwise from the attacker: a council or our file. With `--second`, somebody at that place plays the same game with the same
            // name as the attacker: the councils' notes on both are those on the one who acted weak.
            let five: Vec<Option<Arc<Readable>>> = match (&council, warm.get(slot)) {
                (Some(_), None) => return,
                (Some(council), Some((_, _, told, _))) if open => (1..6usize)
                    .map(|place| {
                        let mine = told.get(&(place as u32))?;
                        let about = |id: u32| mine.get(&if second > 0 && id as usize == second { 0 } else { id }).cloned();
                        let notes = (0..6u32).map(about).collect();
                        (place != second).then(|| Arc::new(Readable::new(Arc::clone(council), Some(Frozen { place, notes }))))
                    })
                    .collect(),
                _ => vec![None; 5],
            };
            let settings = Lbr6Config::named(who).unwrap_or_else(|| panic!("--who: {who}"));
            assert_ne!(who, "wide-h", "nobody plays that one");
            let at_place = |q: usize| -> Shared {
                match q.checked_sub(1).and_then(|k| five[k].as_ref()) {
                    Some(x) => Arc::clone(x) as Shared,
                    None => Arc::clone(&file),
                }
            };
            let seated = |place: usize| Lbr6Setup::new(settings.clone(), (1..6).map(|k| at_place((place + k) % 6)).collect(), Some(Arc::clone(&file))).agent(who);
            let mut others: Vec<Agent> = (1..6).map(|k| if k == second { seated(k) } else { strategy_agent("council", at_place(k)) }).collect();
            if let Some(table) = &among {
                let (session, place) = (warm[slot].0, place_among(warm[slot].0));
                let weak = people(table, args.number("tables", "1316671"), session, false);
                weak.into_iter().enumerate().filter(|(k, _)| k + 1 != place).for_each(|(k, x)| others[k] = x);
            }
            let player = seated(0);
            let book = &council;
            let seen = |x: SessionSeen<'_>| {
                let end = &x.hand.state;
                let seat_of = |id: usize| x.ids.iter().position(|&q| q == id as u32).expect("everybody sits somewhere");
                let (us, bb) = (seat_of(0), end.big_blind() as f64);
                let team: Vec<usize> = if second > 0 { vec![us, seat_of(second)] } else { vec![us] };
                let hand = Starts::get().at(end.hole_cards(us));
                let scores = arena::all_in_equity(end, Some((2000, x.seeds[us]))).unwrap_or_else(|| {
                    let x = end.payouts(&EvalRanker).expect("the hand is over");
                    std::array::from_fn(|p| x.get(p).map_or(0.0, |&x| x as f64))
                });
                let won = if second > 0 { team.iter().map(|&p| scores[p]).sum() } else { x.won };
                let mut row = json!({"slot": slot, "s": x.session, "h": x.number, "seat": (us + 6 - end.button()) % 6, "place": short(Starts::get().place[hand]), "won": short(won / bb)});
                if open {
                    let (mut all, mut could) = (vec![], vec![]);
                    for (k, council) in five.iter().enumerate().filter_map(|(k, x)| Some((k, x.as_ref()?))) {
                        let seat = seat_of(k + 1);
                        let free = free(end, seat);
                        let mine = decisions(end, seat, council.as_ref(), file.as_ref(), &free);
                        // Hands in which it stood before nobody but players that it is sure of: it could act. And how many of them.
                        let about = |id: u32| if second > 0 && id as usize == second { 0 } else { id };
                        let known: Known = std::array::from_fn(|p| warm[slot].2[&(k as u32 + 1)].get(&about(x.ids[p])));
                        let sure = book.as_ref().expect("open").open_against(6, seat, &known);
                        let live = |d: &Decision| (0..6).filter(|&p| p != seat && !d.at.is_folded(p)).collect::<Vec<_>>();
                        if let Some(d) = mine.iter().find(|d| live(d).iter().all(|&p| sure[p].is_some())) {
                            could.push(k + 1);
                            row["several"] = json!(row["several"].as_u64().unwrap_or(0) + (live(d).len() > 1) as u64);
                        }
                        if mine.iter().all(|x| !x.differs) {
                            continue;
                        }
                        let bills = bills(end, seat, &mine, &free, file.as_ref(), mix(x.seeds[seat], 77));
                        let first = mine.iter().position(|x| x.differs).expect("one");
                        let whole = &bills[0];
                        let sum = |x: &[f64]| x.iter().sum::<f64>();
                        let of = |x: &[f64]| short(team.iter().map(|&p| x[p]).sum());
                        all.push(json!({"k": k + 1, "seat": (seat + 6 - end.button()) % 6, "in": live(&mine[first]).len(), "lines": short(whole.lines), "cards": of(&whole.cards), "raw": of(&whole.raw), "calm": of(&whole.calm),
                            "raw_all": short(sum(&whole.raw)), "calm_all": short(sum(&whole.calm)), "d": mine[first..].iter().map(|x| told(x, seat)).collect::<Vec<_>>()}));
                    }
                    row["c"] = json!(all);
                    row["could"] = json!(could);
                    row["att"] = json!(us);
                    let gave = |p: usize| if end.active_mask().count_ones() >= 2 && !end.is_folded(p) { paid(end, p, plain.file(), 1) } else { 0.0 };
                    row["gave"] = short(team.iter().map(|&p| gave(p)).sum());
                }
                writeln!(lines.lock().expect("no thread has died"), "{row}").expect("written");
            };
            let config = SessionConfig { first: slot as u64 * 1000 + part, sessions: parts, threads: 1, ..config.clone() };
            let table = play_sessions(&config, &[player], &|_| others.clone(), &seen).expect("a table");
            assert!(table.iter().all(|x| x.illegal == [0]), "an illegal move");
        };
        let pool = rayon::ThreadPoolBuilder::new().num_threads(config.threads).build().expect("threads");
        pool.install(|| (first..first + slots).into_par_iter().with_max_len(1).for_each(one));
        lines.into_inner().expect("no thread has died").flush().expect("written");
        std::fs::rename(format!("{path}.part"), &path).expect("the rows are written");
        println!("{path}: {:.0} s", from.elapsed().as_secs_f64());
    }
}

/// A player that can be copied in the middle of a hand (`room.rs`).
trait Copied: Player {
    fn copy(&self) -> Box<dyn Copied>;
}

impl<P: Player + Clone + 'static> Copied for P {
    fn copy(&self) -> Box<dyn Copied> {
        Box::new(self.clone())
    }
}

type Moodies = Vec<Option<Box<dyn Copied>>>;

thread_local! {
    /// The players with moods as they were when the hand began, by seat (`room.rs`).
    static MOODS: RefCell<Vec<(usize, Box<dyn Copied>)>> = const { RefCell::new(vec![]) };
    /// What the council of each arm had written down after the last hand and after the one before it.
    static NOTES: RefCell<HashMap<usize, [HashMap<u32, Notes>; 2]>> = RefCell::new(HashMap::new());
}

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

enum Rest<'a> {
    Same(&'a mut [Box<dyn Player>]),
    Moody(&'a Moodies),
}

/// What two moves of ours at `s` differ by, in chips, with everybody's own cards: `room.rs`'s.
fn price(s: &State, moves: [Action; 2], seeds: u64, n: u64, file: &Council, others: &mut Rest<'_>, ids: &[u32]) -> f64 {
    let us = s.current_player().expect("our turn");
    let mut sum = 0;
    let mut probs = ActionProbs::new();
    for k in 0..n {
        let seed = mix(seeds, k);
        let mut dice = Dice::new(seed);
        let mut deal = *s.deal();
        let mut used = deal.hole.iter().fold(mask(s.board()), |m, h| m | mask(h));
        deal.board[s.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
        let dealt = s.with_deal(deal).expect("different cards");
        for (action, sign) in moves.into_iter().zip([1, -1]) {
            let mut at = dealt.clone();
            let mut moods: Moodies = if let Rest::Moody(all) = others { all.iter().map(|x| x.as_ref().map(|x| (**x).copy())).collect() } else { vec![] };
            at.apply(action).expect("a legal move");
            while let Some(p) = at.current_player() {
                let view = View::new(&at, p, mix(seed, 7 + p as u64));
                let action = match others {
                    _ if p == us => file.home(&view, &at, &mut probs),
                    Rest::Same(all) => all[ids[p] as usize - 1].act(&view),
                    Rest::Moody(_) => moods[p].as_mut().expect("a player").act(&view.with_ids(ids)),
                };
                at.apply(action).expect("a legal move");
            }
            sum += sign * at.payouts(&EvalRanker).expect("the hand is over")[us];
        }
    }
    sum as f64 / n as f64
}

fn weak(args: &Args) {
    let (table, tables) = (args.get("table", ""), args.number("tables", "1316671"));
    let moody = table == "folk" || table == "gut";
    let people = |session: u64| people(&table, tables, session, true);
    let judge = args.plain();
    let file = Readable::new(Arc::clone(&judge), None);
    let (words, names) = (args.get("council", ""), args.get("name", ""));
    let councils: Vec<Arc<Council>> = words.split(',').map(|x| args.open(x)).collect();
    let config = args.config(args.number("seed", "0"));
    let hear = |arm: usize| -> Listener {
        Arc::new(move |_: u64, _: u32, _: u32, notes: &HashMap<u32, Notes>| NOTES.with_borrow_mut(|all| all.entry(arm).or_default()[1] = notes.clone()))
    };
    let arms: Vec<Agent> = councils.iter().enumerate().map(|(k, x)| heard("council", Arc::clone(x), Some(hear(k)))).collect();
    let lines: Vec<Lines> = names.split(',').map(|name| out(&format!("{}/{name}_{table}_{}.jsonl.part", args.get("to", "."), config.first))).collect();
    let pricing = args.number("price", "60");
    let bill = args.number("bill", "1") == 1;
    let seen = |x: SessionSeen<'_>| {
        let end = &x.hand.state;
        let (us, bb) = (x.ids.iter().position(|&id| id == 0).expect("we sit somewhere"), end.big_blind() as f64);
        let mut moods: Moodies = (0..if moody { 6 } else { 0 }).map(|_| None).collect();
        MOODS.with_borrow_mut(|all| all.drain(..).for_each(|(seat, player)| moods[seat] = Some(player)));
        // The notes as they were when the hand began, by seat.
        let notes: HashMap<u32, Notes> = NOTES.with_borrow_mut(|all| {
            let [before, after] = all.entry(x.arm).or_default();
            if x.number == 0 {
                before.clear();
            }
            std::mem::replace(before, after.clone())
        });
        let council = &councils[x.arm];
        let known: Known = std::array::from_fn(|seat| notes.get(&x.ids[seat]));
        let unlike = council.open_against(6, us, &known);
        // How surely each of them isn't one of us: the logarithm of the odds; the gate is at 2.94. 0 for somebody of whom nothing is known.
        let odds: Vec<f64> = (0..6).map(|p| known[p].filter(|_| p != us).map_or(0.0, |x| x.unlike_us(x.foretold().iter().map(|_| 0.0)))).collect();
        let sure = (0..6).filter(|&p| unlike[p].is_some()).fold(0u32, |m, p| m | 1 << p);
        let shown = end.active_mask().count_ones() >= 2;
        let gave: Vec<f64> = (0..6).map(|p| if p != us && shown && !end.is_folded(p) { paid(end, p, judge.file(), 1) } else { 0.0 }).collect();
        // Where the council could act or did: the bill.
        let game = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), 0, end.button()).expect("a table");
        let mut at = State::new(&game, *end.deal()).expect("the same cards");
        let mut others: Vec<Box<dyn Player>> = vec![];
        let mut probs = ActionProbs::new();
        // By decision: what our move won more than the file's.
        let (mut gains, mut homes, mut lives, mut spots, mut could) = (vec![], vec![], vec![], vec![], false);
        for (k, m) in end.history().iter().enumerate() {
            if m.seat as usize == us {
                let home = judge.home(&View::new(&at, us, x.seeds[us]), &at, &mut probs);
                let live = (0..6).filter(|&p| p != us && !at.is_folded(p)).fold(0u32, |m, p| m | 1 << p);
                could |= live & !sure == 0 || home != m.action;
                let mut chips = 0.0;
                if home != m.action && pricing > 0 {
                    if others.is_empty() && !moody {
                        others = people(x.session).iter().map(Agent::player).collect();
                    }
                    let mut rest = if moody { Rest::Moody(&moods) } else { Rest::Same(&mut others) };
                    chips = price(&at, [m.action, home], mix(mix(x.seeds[us], 60), k as u64), pricing, &judge, &mut rest, x.ids);
                }
                gains.push(chips / bb);
                lives.push(live);
                // Where we stand and what we did: street, pot, bet, what we have in, and to how much we raised (0: we didn't).
                let to = if let Action::RaiseTo(to) = m.action { to as f64 / bb } else { 0.0 };
                spots.push(line(&[at.street().index() as f64, at.pot() as f64 / bb, at.max_bet() as f64 / bb, at.bets()[us] as f64 / bb, to, match m.action {
                    Action::Fold => 0.0,
                    Action::RaiseTo(_) => 2.0,
                    _ => 1.0,
                }]));
                homes.push(match home {
                    Action::Fold => 0,
                    Action::Check | Action::Call => 1,
                    Action::RaiseTo(_) => 2,
                } + if home != m.action { 10 } else { 0 });
            }
            if moody && m.seat as usize != us {
                let seat = m.seat as usize;
                moods[seat].as_mut().expect("a player").act(&View::new(&at, seat, x.seeds[seat]).with_ids(x.ids));
            }
            at.apply(m.action).expect("a legal move");
        }
        let mut row = json!({"s": x.session, "h": x.number, "ids": x.ids, "us": us, "button": end.button(), "sure": sure, "won": short(x.won / bb), "gave": line(&gave), "odds": line(&odds)});
        if could {
            row["end"] = short(end.pot() as f64 / bb);
            row["gain"] = json!(line(&gains));
            row["home"] = json!(homes);
            row["live"] = json!(lives);
            row["spot"] = json!(spots);
            if bill {
                let turned: Vec<Option<Notes>> = (0..6).map(|k| if k == 0 { None } else { known[(us + k) % 6].cloned() }).collect();
                let readable = Readable::new(Arc::clone(council), Some(Frozen { place: 0, notes: turned })).with_seldom(0.01);
                let free = free(end, us);
                let mine = decisions(end, us, &readable, &file, &free);
                let bills = bills(end, us, &mine, &free, &file, mix(x.seeds[us], 77));
                row["last"] = json!(mine.iter().rposition(|d| d.differs));
                row["b"] = json!(bills.iter().map(billed).collect::<Vec<_>>());
            }
        }
        writeln!(lines[x.arm].lock().expect("no thread has died"), "{row}").expect("written");
    };
    let from = std::time::Instant::now();
    let rows = play_sessions(&config, &arms, &people, &seen).expect("a table");
    assert!(rows.iter().all(|x| x.illegal.iter().all(|&n| n == 0)), "an illegal move");
    for (file, name) in lines.into_iter().zip(names.split(',')) {
        file.into_inner().expect("no thread has died").flush().expect("written");
        let path = format!("{}/{name}_{table}_{}.jsonl", args.get("to", "."), config.first);
        std::fs::rename(format!("{path}.part"), &path).expect("the rows are written");
    }
    println!("{table}: {} sessions, {:.0} s", rows.len(), from.elapsed().as_secs_f64());
}
