//! Do real people call big bets as often as our models think? **A measurement on recorded hands**, and no table is played for it.
//!
//! ```text
//! big count LINES OUT                     every time somebody faces a bet, and what they did
//! big ask LINES CASES OUT [--threads 4]   the same places through the models' eyes, at the cases that CASES names
//! big play MAKER SESSIONS LINES           the control: hands that our own practice players play (G, T, D or R), as such lines
//! ```
//!
//! LINES comes from `docs/research/runs/council/big_bets/pull.py`, sorted by table and time. It stays out of the repo and so does OUT; only what
//! `read.py` there makes of many people together goes in. **What somebody did is an observation and no label of good play.**
//!
//! `count` writes OUT/faced.bin, 22 bytes a decision (see [`Faced`]), and OUT/people.csv: hands, hands entered, and whether the council's single
//! people were learned from this person. People and tables are plain numbers there, in the order they come.
//!
//! CASES has two numbers a line: the line of the hand, from 0, and the number of the move in it. `ask` gives each model what the council's notes would have:
//! the player's last [`NOTES`] hands at this table, with the cards they turned up, and this hand up to the bet. Then the [`ASKED`] best of a kind say how
//! often such a player folds, calls and raises here, over all the hands that they may hold by each model's own reading, weighed as in the council.
//!
//! `play` is there to test the way itself: six practice players of one maker, 300 hands a session, with nothing in the lines but what the table saw. Put
//! through `count` and `ask`, the kind that made them should be right about them. If it isn't, the fault is here and not in the people.

use std::collections::HashMap;
use std::io::{BufRead, BufReader, BufWriter, Write};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

use arena::{play_sessions, SessionConfig, SessionSeen};
use council::cards::mask;
use council::models::{library_with, likely_before, range, Boards, Kind, Model};
use council::people::{self, Moods, PEOPLE};
use council::spot::{Did, Seen};
use council::unlike;
use nlhe::{card_string, Action};
use rayon::prelude::*;

#[allow(dead_code)] // Some of it is for other programs.
#[path = "players/own.rs"]
mod own;
#[path = "players/recorded.rs"]
mod recorded;
use recorded::{moods, size, still_in, Look, Recorded};

/// Hands of notes.
const NOTES: usize = 60;
/// Somebody who was away for longer, in seconds, sits down anew.
const AWAY: u32 = 1800;
/// Models of a kind that are asked, as in the council.
const ASKED: usize = 12;
/// The council's own floors (`council::notes`).
const LEAST_HAND: f64 = 1e-3;
const LEAST_SHOWN: f64 = 0.02;
const KINDS: [Kind; 5] = [Kind::Invented, Kind::Learned, Kind::Doubles, Kind::Amateurs, Kind::People];

/// Whether the council's single people were learned from somebody with this hash (`docs/research/runs/council/people/own/pull.py`).
fn learned_from(person: u64) -> bool {
    (person >> 32) % 5 < 2
}

/// One decision against a bet, as it is written: line, table and person (u32 each), move, street, players still in, what they did, whether they entered this
/// hand by choice (u8 each), one empty byte, and the size of the bet (f32).
struct Faced([u8; 22]);

impl Faced {
    fn new(numbers: [u32; 3], small: [u8; 5], size: f32) -> Faced {
        let mut x = [0; 22];
        numbers.iter().enumerate().for_each(|(i, n)| x[4 * i..4 * i + 4].copy_from_slice(&n.to_le_bytes()));
        x[12..17].copy_from_slice(&small);
        x[18..22].copy_from_slice(&size.to_le_bytes());
        Faced(x)
    }
}

fn count(lines: &str, out: &str) {
    let file = BufReader::with_capacity(1 << 20, std::fs::File::open(lines).expect("LINES: a file"));
    let mut faced = BufWriter::with_capacity(1 << 20, std::fs::File::create(format!("{out}/faced.bin")).expect("OUT: a folder"));
    let (mut tables, mut people): (HashMap<u64, u32>, HashMap<u64, u32>) = Default::default();
    // By person: hands, hands entered, whether the single people were learned from them.
    let mut known: Vec<(u32, u32, bool)> = vec![];
    let (mut left_out, mut kept, mut decisions): (HashMap<&str, u64>, u64, u64) = Default::default();
    let mut rows = vec![];
    for (i, line) in file.lines().enumerate() {
        let hand = match Recorded::of_line(&line.expect("a line")) {
            Ok(hand) => hand,
            Err(why) => {
                *left_out.entry(why).or_default() += 1;
                continue;
            }
        };
        kept += 1;
        let n = tables.len() as u32;
        let table = *tables.entry(hand.table).or_insert(n);
        let who = hand.people.map(|x| {
            let n = people.len() as u32;
            *people.entry(x).or_insert_with(|| {
                known.push((0, 0, learned_from(x)));
                n
            })
        });
        for (seat, &who) in who.iter().enumerate() {
            known[who as usize].0 += 1;
            known[who as usize].1 += hand.entered[seat] as u32;
        }
        rows.clear();
        hand.follow(|k, s, action| {
            if let Some(x) = size(s) {
                let seat = s.current_player().expect("somebody to act");
                let small = [k as u8, s.street().index() as u8, still_in(s) as u8, Did::of(action) as u8, hand.entered[seat] as u8];
                rows.push(Faced::new([i as u32, table, who[seat]], small, x as f32));
            }
        });
        decisions += rows.len() as u64;
        rows.iter().for_each(|x| faced.write_all(&x.0).expect("written"));
    }
    let mut f = BufWriter::new(std::fs::File::create(format!("{out}/people.csv")).expect("written"));
    writeln!(f, "hands,entered,learned").expect("written");
    known.iter().for_each(|x| writeln!(f, "{},{},{}", x.0, x.1, x.2 as u8).expect("written"));
    println!("{kept} hands, {} tables, {} people, {decisions} decisions against a bet; left out: {left_out:?}", tables.len(), people.len());
}

/// What a model knows a player by: the logarithm of the chance of all they were seen doing, as `council::notes` adds it up.
fn note(library: &[Vec<Model>], look: &Look, notes: &mut [Vec<f64>]) {
    if look.seen.is_empty() {
        return;
    }
    let boards = boards_of(look);
    let held = look.shown.map(|x| council::cards::Starts::get().at(x));
    let early = look.seen.iter().all(|o| o.street == 0);
    for (kind, notes) in library.iter().zip(notes) {
        for (model, note) in kind.iter().zip(notes) {
            let chance: f64 = match held {
                Some(i) => look.seen.iter().map(|o| model.chance(&boards, o, i).max(LEAST_SHOWN)).product(),
                None if early => likely_before(model, &look.seen),
                None => range(model, &boards, &look.seen, look.dead()).1,
            };
            *note += chance.max(LEAST_HAND).ln();
        }
    }
}

fn boards_of(look: &Look) -> Boards {
    let mut boards = Boards::default();
    (3..=look.board.len()).for_each(|n| boards.see(&look.board[..n]));
    boards
}

/// The chances of folding, calling and raising by the best models of a kind.
struct Say([f64; 3]);

const MOVES: [Did; 3] = [Did::Fold, Did::Call, Did::Raise];

/// What `hand`'s player at move `at` is thought to do, by kind: with the notes on `before`, and without any.
fn ask(library: &[Vec<Model>], order: &[Vec<usize>], hand: &Recorded, at: usize, before: &[&Recorded], moods: &dyn Fn(usize) -> Moods) -> [Vec<Say>; 2] {
    let mut notes: Vec<Vec<f64>> = library.iter().map(|x| vec![0.0; x.len()]).collect();
    // The hand up to the move, and the move itself as it could be.
    let (mut seen, mut asked, mut boards, mut board) = (vec![], vec![], Boards::default(), vec![]);
    let mut spots = vec![];
    hand.follow(|k, s, action| if k <= at { spots.push((s.clone(), action)) });
    let seat = spots[at].0.current_player().expect("somebody to act");
    let person = hand.people[seat];
    let now = moods(before.len());
    for (k, (s, action)) in spots.iter().enumerate() {
        if s.board().len() >= 3 {
            boards.see(s.board());
        }
        if s.current_player() != Some(seat) {
            continue;
        }
        if k < at {
            seen.push(Seen::new(s, *action).feeling(&now));
        } else {
            board = s.board().to_vec();
            let here = Seen::new(s, Action::Fold).feeling(&now);
            let may = [true, true, here.facts.can_raise];
            asked = MOVES.iter().zip(may).map(|(&did, may)| may.then(|| Seen { did, ..here.clone() })).collect::<Vec<_>>();
        }
    }
    let first = before.len().saturating_sub(NOTES);
    for (k, hand) in before.iter().enumerate().skip(first) {
        let seat = hand.seat_of(person).expect("they played it");
        note(library, &Look::at(hand, seat, &moods(k)), &mut notes);
    }
    let dead = mask(&board);
    let say = |kind: usize, notes: &[f64]| {
        let mut best = order[kind].clone();
        best.sort_by(|&a, &b| notes[b].total_cmp(&notes[a]));
        best.truncate(ASKED);
        let most = notes[best[0]];
        let mut all = [0.0; 3];
        for i in best {
            let model = &library[kind][i];
            let (weights, chance) = range(model, &boards, &seen, dead);
            let sum: f64 = weights.iter().sum();
            if sum <= 0.0 {
                continue;
            }
            let does: [f64; 3] = std::array::from_fn(|k| {
                asked[k].as_ref().map_or(0.0, |o| {
                    let mut w = weights.clone();
                    model.weigh(&boards, o, &mut w);
                    w.iter().sum::<f64>()
                })
            });
            // Models with a floor under each chance say a little more than 1 in all.
            let whole: f64 = does.iter().sum();
            let counts = (notes[i] - most).exp() * chance;
            all.iter_mut().zip(does).for_each(|(a, x)| *a += counts * x / whole);
        }
        let whole: f64 = all.iter().sum();
        Say(all.map(|x| x / whole))
    };
    let none: Vec<Vec<f64>> = library.iter().map(|x| vec![0.0; x.len()]).collect();
    [&notes, &none].map(|notes| (0..library.len()).map(|kind| say(kind, &notes[kind])).collect())
}

fn ask_all(lines: &str, cases: &str, out: &str, threads: usize) {
    let mut wanted: HashMap<usize, Vec<usize>> = HashMap::new();
    let cases = std::fs::read_to_string(cases).expect("CASES: a file");
    for line in cases.lines() {
        let (line, k) = line.split_once(' ').expect("two numbers a line");
        wanted.entry(line.parse().expect("a number")).or_default().push(k.parse().expect("a number"));
    }
    let library = library_with(&KINDS, 1, people::own().as_ref(), None);
    let order: Vec<Vec<usize>> = library.iter().map(|x| unlike::order(x)).collect();
    // The hands of one table, and which of them have a case.
    type Table = (Vec<Recorded>, Vec<(usize, usize, usize)>);
    let done = AtomicUsize::new(0);
    let one = |table: &[Recorded], &(line, at, k): &(usize, usize, usize)| -> String {
        let hand = &table[at];
        let mut turn = None;
        hand.follow(|i, s, _| if i == k { turn = s.current_player() });
        let person = hand.people[turn.expect("a move of the hand")];
        // Back in time, as long as they sat there.
        let (mut before, mut time) = (vec![], hand.time);
        for x in table[..at].iter().rev().filter(|x| x.seat_of(person).is_some()) {
            if time - x.time > AWAY {
                break;
            }
            time = x.time;
            before.push(x);
        }
        before.reverse();
        let feels = |n: usize| moods(before[..n].iter().copied(), person);
        let says = ask(&library, &order, hand, k, &before, &feels);
        let n = done.fetch_add(1, Ordering::Relaxed) + 1;
        if n % 1000 == 0 {
            eprintln!("{n} asked");
        }
        let numbers: Vec<String> = says.iter().flatten().flat_map(|x| x.0).map(|x| format!("{x:.5}")).collect();
        format!("{line},{k},{},{}", before.len().min(NOTES), numbers.join(","))
    };
    let pool = rayon::ThreadPoolBuilder::new().num_threads(threads).build().expect("a thread pool");
    let mut f = BufWriter::new(std::fs::File::create(out).expect("OUT: a file"));
    let head: Vec<String> = ["", "0"].iter().flat_map(|n| KINDS.iter().flat_map(move |k| ["f", "c", "r"].map(|m| format!("{}{n}{m}", k.letter())))).collect();
    writeln!(f, "line,move,notes,{}", head.join(",")).expect("written");
    let mut say = |tables: &mut Vec<Table>| {
        let jobs: Vec<(&[Recorded], &(usize, usize, usize))> = tables.iter().flat_map(|(hands, cases)| cases.iter().map(move |x| (&hands[..], x))).collect();
        let rows: Vec<String> = pool.install(|| jobs.par_iter().map(|(table, case)| one(table, case)).collect());
        rows.iter().for_each(|x| writeln!(f, "{x}").expect("written"));
        f.flush().expect("written");
        tables.clear();
    };
    let file = BufReader::with_capacity(1 << 20, std::fs::File::open(lines).expect("LINES: a file"));
    let (mut tables, mut table): (Vec<Table>, Table) = Default::default();
    for (i, line) in file.lines().enumerate() {
        let Ok(hand) = Recorded::of_line(&line.expect("a line")) else { continue };
        if table.0.last().is_some_and(|x| x.table != hand.table) {
            let whole = std::mem::take(&mut table);
            if !whole.1.is_empty() {
                tables.push(whole);
            }
            if tables.iter().map(|x| x.1.len()).sum::<usize>() >= 400 {
                say(&mut tables);
            }
        }
        table.0.push(hand);
        let at = table.0.len() - 1;
        table.1.extend(wanted.get(&i).into_iter().flatten().map(|&k| (i, at, k)));
    }
    if !table.1.is_empty() {
        tables.push(table);
    }
    say(&mut tables);
    println!("{} asked", done.load(Ordering::Relaxed));
}

/// The seed of the control's players and cards (`PLAN.md`).
const CONTROL: u64 = 1_318_537;

fn play(maker: &str, sessions: u64, out: &str) {
    let maker = own::maker(maker).unwrap_or_else(|| panic!("{maker}: G, T, D or R"));
    let config = SessionConfig { threads: 4, ..SessionConfig::new(CONTROL, sessions) };
    let lines: Mutex<Vec<(u64, u64, String)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let s = &x.hand.state;
        // Seat 0 of a line is the small blind. Everybody gets a number whose hash says that no single people were learned from them.
        let seats: Vec<usize> = (1..=6).map(|i| (s.button() + i) % 6).collect();
        let place = |seat: usize| seats.iter().position(|&x| x == seat).expect("six seats");
        let words = |each: &dyn Fn(usize) -> String| seats.iter().map(|&seat| each(seat)).collect::<Vec<_>>().join(" ");
        let up = |seat: usize| s.active_mask().count_ones() >= 2 && !s.is_folded(seat);
        let hand = |seat: usize| s.hole_cards(seat).map(card_string).concat();
        let moves = s.history().iter().map(|m| match m.action {
            Action::Fold => format!("{}:f", place(m.seat as usize)),
            Action::RaiseTo(to) => format!("{}:r:{to}", place(m.seat as usize)),
            _ => format!("{}:c", place(m.seat as usize)),
        });
        let line = format!(
            "{:x}|{:08}|{:x}|{}|{}|{}|{}|{}|-|{}",
            x.session + 1, 60 * x.number, x.number,
            words(&|seat| format!("{:x}", (2_u64 << 32) + 6 * x.session + x.ids[seat] as u64)),
            words(&|seat| s.starting_stacks()[seat].to_string()),
            s.small_blind(),
            words(&|seat| if up(seat) { hand(seat) } else { "--".into() }),
            if s.board().is_empty() { "-".into() } else { s.board().iter().map(|&c| card_string(c)).collect::<String>() },
            moves.collect::<Vec<_>>().join(" ")
        );
        lines.lock().expect("no thread has died").push((x.session, x.number, line));
    };
    // The sixth player is the same at every table, one more of the maker's.
    let sixth = own::agents(maker, CONTROL, sessions).swap_remove(0);
    play_sessions(&config, &[sixth], &|session| own::agents(maker, CONTROL, session), &seen).expect("a table");
    let mut lines = lines.into_inner().expect("no thread has died");
    lines.sort();
    let mut f = BufWriter::new(std::fs::File::create(out).expect("LINES: a file"));
    lines.iter().for_each(|x| writeln!(f, "{}", x.2).expect("written"));
    println!("{} hands", lines.len());
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let words: Vec<&str> = words.iter().map(String::as_str).collect();
    assert_eq!(people::own().expect("the council has people of its own").count, PEOPLE);
    match words[..] {
        ["count", lines, out] => count(lines, out),
        ["ask", lines, cases, out] => ask_all(lines, cases, out, 4),
        ["ask", lines, cases, out, "--threads", n] => ask_all(lines, cases, out, n.parse().expect("--threads: a number")),
        ["play", maker, sessions, out] => play(maker, sessions.parse().expect("SESSIONS: a number"), out),
        _ => panic!("big count LINES OUT, big play MAKER SESSIONS LINES, or big ask LINES CASES OUT [--threads N]"),
    }
}
