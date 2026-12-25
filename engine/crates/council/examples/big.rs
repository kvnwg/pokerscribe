//! Do real people call big bets as often as our models think? **A measurement on recorded hands**, and no table is played for it.
//!
//! ```text
//! big count LINES OUT                     every time somebody faces a bet, and what they did
//! big ask LINES CASES OUT [--threads 4]   the same places through the models' eyes, at the cases that CASES names
//! big play MAKER SESSIONS LINES           the control: hands that our own practice players play (G, T, D or R), as such lines
//! big truth MAKER SESSIONS LINES CASES OUT  the control's truth: what those very players do there, by their own strategies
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
//! **The cards of the others count too:** whoever bets big holds good cards more often, and those are then missing from this player's hand. The council knows
//! its own cards. Here nobody's are known, so everybody else still in is read by the same models ([`others_hold`]).
//!
//! `play` is there to test the way itself: six practice players of one maker, 300 hands a session, with nothing in the lines but what the table saw. Put
//! through `count` and `ask`, the kind that made them should be right about them. If it isn't, the fault is here and not in the people.

use std::collections::HashMap;
use std::io::{BufRead, BufReader, BufWriter, Write};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

use arena::{play_sessions, SessionConfig, SessionSeen};
use council::cards::{mask, Starts, HANDS};
use council::models::{library_with, likely_before, range, Boards, Kind, Model};
use council::people::{self, Moods, PEOPLE};
use council::spot::{Did, Seen, SEATS};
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
    let held = look.shown.map(|x| Starts::get().at(x));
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

const MOVES: [Did; 3] = [Did::Fold, Did::Call, Did::Raise];

/// A hand up to a move: what everybody did before it, by seat, and the move itself as it could be.
struct Spot {
    boards: Boards,
    dead: u64,
    seat: usize,
    live: Vec<usize>,
    seen: [Vec<Seen>; SEATS],
    /// By [`MOVES`]; `None`: the rules don't allow it.
    may: [Option<Seen>; 3],
}

impl Spot {
    fn at(hand: &Recorded, at: usize, moods: &Moods) -> Spot {
        let mut now = None;
        hand.follow(|k, s, _| if k == at { now = Some(s.clone()) });
        let now = now.expect("a move of the hand");
        let seat = now.current_player().expect("somebody to act");
        let mut spot = Spot {
            boards: Boards::default(),
            dead: mask(now.board()),
            seat,
            live: (0..now.num_players()).filter(|&p| p != seat && !now.is_folded(p)).collect(),
            seen: Default::default(),
            may: Default::default(),
        };
        hand.follow(|k, s, action| {
            if k <= at {
                spot.boards.see(s.board());
            }
            if k < at {
                let p = s.current_player().expect("somebody to act");
                let o = Seen::new(s, action);
                spot.seen[p].push(if p == seat { o.feeling(moods) } else { o });
            }
        });
        let here = Seen::new(&now, Action::Fold).feeling(moods);
        let may = [true, true, here.facts.can_raise];
        spot.may = std::array::from_fn(|k| may[k].then(|| Seen { did: MOVES[k], ..here.clone() }));
        spot
    }

    /// [`range`] for `p`, also for a strategy that is known.
    fn range(&self, model: &Model, p: usize) -> Vec<f64> {
        let mut weights: Vec<f64> = Starts::get().hands.iter().map(|h| if self.dead & mask(h) == 0 { 1.0 } else { 0.0 }).collect();
        self.seen[p].iter().for_each(|o| model.weigh_at(&self.boards, o, &o.at, &mut weights));
        weights
    }

    /// How often each of [`MOVES`] is made by somebody of `model` whose hands are weighed so. Models with a floor under each chance say a little more than 1 in all.
    fn does(&self, model: &Model, weights: &[f64]) -> [f64; 3] {
        let all = self.may.each_ref().map(|o| {
            o.as_ref().map_or(0.0, |o| {
                let mut w = weights.to_vec();
                model.weigh_at(&self.boards, o, &o.at, &mut w);
                w.iter().sum()
            })
        });
        normal(all)
    }
}

fn normal(all: [f64; 3]) -> [f64; 3] {
    let whole: f64 = all.iter().sum();
    all.map(|x| x / whole)
}

/// By hand: the chance that somebody whose hands are weighed so holds none of its cards.
fn leaves(weights: &[f64]) -> Vec<f64> {
    let hands = &Starts::get().hands;
    let (mut by_card, mut all) = ([0.0; 52], 0.0);
    for (h, w) in hands.iter().zip(weights) {
        h.iter().for_each(|&c| by_card[c as usize] += w);
        all += w;
    }
    hands.iter().zip(weights).map(|(h, w)| ((all - by_card[h[0] as usize] - by_card[h[1] as usize] + w) / all).max(0.0)).collect()
}

/// By hand: how likely it is that nobody else in `seats` holds one of its cards, where `range` says how each of them is weighed.
fn others_hold(seats: &[usize], range: impl Fn(usize) -> Vec<f64>) -> Vec<f64> {
    let mut free = vec![1.0; HANDS];
    for &p in seats {
        let weights = range(p);
        if weights.iter().sum::<f64>() > 0.0 {
            free.iter_mut().zip(leaves(&weights)).for_each(|(a, b)| *a *= b);
        }
    }
    free
}

/// What `spot`'s player is thought to do, by kind: with these notes, and without any.
fn ask(library: &[Vec<Model>], order: &[Vec<usize>], spot: &Spot, notes: &[Vec<f64>]) -> [Vec<[f64; 3]>; 2] {
    // Everybody else is read by the first models of our own four kinds, each kind with the same say, and without notes.
    let read = |p: usize| {
        let mut all = vec![0.0; HANDS];
        for (kind, order) in library.iter().zip(order).take(Kind::ALL.len()) {
            let of_kind = order.iter().take(ASKED).fold(vec![0.0; HANDS], |sum, &i| sum.iter().zip(spot.range(&kind[i], p)).map(|(a, b)| a + b).collect());
            let whole: f64 = of_kind.iter().sum();
            if whole > 0.0 {
                all.iter_mut().zip(of_kind).for_each(|(a, x)| *a += x / whole);
            }
        }
        all
    };
    let free = others_hold(&spot.live, read);
    let live = Starts::get().hands.iter().filter(|h| spot.dead & mask(&h[..]) == 0).count() as f64;
    let say = |kind: usize, notes: &[f64]| {
        let mut best = order[kind].clone();
        best.sort_by(|&a, &b| notes[b].total_cmp(&notes[a]));
        best.truncate(ASKED);
        let most = notes[best[0]];
        let (mut all, mut whole) = ([0.0; 3], 0.0);
        for &i in &best {
            let model = &library[kind][i];
            let mut weights = spot.range(model, spot.seat);
            let counts = (notes[i] - most).exp() * weights.iter().sum::<f64>() / live;
            weights.iter_mut().zip(&free).for_each(|(w, x)| *w *= x);
            if counts > 0.0 && weights.iter().sum::<f64>() > 0.0 {
                all.iter_mut().zip(spot.does(model, &weights)).for_each(|(a, x)| *a += counts * x);
                whole += counts;
            }
        }
        if whole > 0.0 {
            return normal(all);
        }
        // None of them could have acted so: any hand, then, as in the council.
        let any: Vec<f64> = Starts::get().hands.iter().zip(&free).map(|(h, x)| if spot.dead & mask(h) == 0 { *x } else { 0.0 }).collect();
        spot.does(&library[kind][best[0]], &any)
    };
    let none: Vec<Vec<f64>> = library.iter().map(|x| vec![0.0; x.len()]).collect();
    [notes, &none].map(|notes| (0..library.len()).map(|kind| say(kind, &notes[kind])).collect())
}

/// The moves that CASES names, by line.
fn cases_of(cases: &str) -> HashMap<usize, Vec<usize>> {
    let mut wanted: HashMap<usize, Vec<usize>> = HashMap::new();
    for line in std::fs::read_to_string(cases).expect("CASES: a file").lines() {
        let (line, k) = line.split_once(' ').expect("two numbers a line");
        wanted.entry(line.parse().expect("a number")).or_default().push(k.parse().expect("a number"));
    }
    wanted
}

fn ask_all(lines: &str, cases: &str, out: &str, threads: usize) {
    let wanted = cases_of(cases);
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
        let mut notes: Vec<Vec<f64>> = library.iter().map(|x| vec![0.0; x.len()]).collect();
        for (n, x) in before.iter().enumerate().skip(before.len().saturating_sub(NOTES)) {
            note(&library, &Look::at(x, x.seat_of(person).expect("they played it"), &feels(n)), &mut notes);
        }
        let says = ask(&library, &order, &Spot::at(hand, k, &feels(before.len())), &notes);
        let n = done.fetch_add(1, Ordering::Relaxed) + 1;
        if n % 1000 == 0 {
            eprintln!("{n} asked");
        }
        let numbers: Vec<String> = says.iter().flatten().flatten().map(|x| format!("{x:.5}")).collect();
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

/// How often the control's players stay in at these cases by their own strategies: with nobody else's cards counted, with those of everybody still in, and with
/// everybody's, all of them read by their own strategies too.
fn truth(maker: &str, sessions: u64, lines: &str, cases: &str, out: &str) {
    let maker = own::maker(maker).unwrap_or_else(|| panic!("{maker}: G, T, D or R"));
    let wanted = cases_of(cases);
    let tables: Vec<Vec<Model>> = (0..=sessions).map(|session| own::truth(maker, CONTROL, session)).collect();
    // The numbers that `play` gave them.
    let of = |person: u64| {
        let n = person - (2 << 32);
        if n % 6 == 0 { &tables[sessions as usize][0] } else { &tables[(n / 6) as usize][(n % 6) as usize - 1] }
    };
    let file = std::fs::read_to_string(lines).expect("LINES: a file");
    let one = |(i, line): (usize, &str)| -> String {
        let Some(moves) = wanted.get(&i) else { return String::new() };
        let hand = Recorded::of_line(line).expect("it was counted");
        let each = |&k: &usize| {
            let spot = Spot::at(&hand, k, &Moods::default());
            let me = of(hand.people[spot.seat]);
            let all: Vec<usize> = (0..SEATS).filter(|&p| p != spot.seat).collect();
            let stays = [&[][..], &spot.live, &all].map(|seats| {
                let free = others_hold(seats, |p| spot.range(of(hand.people[p]), p));
                let weights: Vec<f64> = spot.range(me, spot.seat).iter().zip(free).map(|(a, b)| a * b).collect();
                1.0 - spot.does(me, &weights)[0]
            });
            format!("{i},{k},{:.5},{:.5},{:.5}\n", stays[0], stays[1], stays[2])
        };
        moves.iter().map(each).collect()
    };
    let all: Vec<&str> = file.lines().collect();
    let rows: Vec<String> = all.par_iter().enumerate().map(|(i, x)| one((i, x))).collect();
    std::fs::write(out, format!("line,move,alone,still_in,all\n{}", rows.concat())).expect("OUT: a file");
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
        ["truth", maker, sessions, lines, cases, out] => truth(maker, sessions.parse().expect("SESSIONS: a number"), lines, cases, out),
        _ => panic!("big count LINES OUT, big play MAKER SESSIONS LINES, big truth MAKER SESSIONS LINES CASES OUT, or big ask LINES CASES OUT [--threads N]"),
    }
}
