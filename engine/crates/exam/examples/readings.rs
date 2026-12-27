//! How several files read the others' moves, beside the player's real chances: raw numbers to try guesses on, without any search.
//!
//! ```text
//! readings OUT TABLE SEED FIRST COUNT HANDS THREADS FILE [FILE...] [like:CARD_TABLES...] [solver:OPTIONS]
//! ```
//!
//! The first FILE sits in the seat and is played plain, as in the example `truth`: the same SEED, numbers and HANDS give the same rivers. TABLE as there.
//! Standard output: a JSON line for each table number, with what the others did in every hand and how well each file foretold it, and an entry for each
//! river of two. OUT/NUMBER.f32 holds, river by river, how strong each of the 1,081 hands is on the board (the share of all hands it beats) and then, move by move, the chance of each of the 1,081 hands to make the move: by the player itself, by each FILE, by the first
//! FILE blurred over the groups of each of the CARD_TABLES, and by a solve of
//! the flop and the turn with these OPTIONS (as in an `over:` name) on the seat's file.

use std::io::Write;
use std::path::Path;
use std::sync::Arc;

use arena::Agent;
use abstraction::Abstraction;
use exam::reads::{foretold, regroup, Moves, Reader, Searcher, NAMES};
use exam::truth::{whole, Five, Shared, Weak, HERO};
use exam::{table, Kind};
use lbr::PublicState;
use nlhe::{Action, Card, State, Street};
use rayon::prelude::*;
use search::quality::rest::Hands;
use search::table::RoundRoot;
use serde_json::{json, Value};

struct Job {
    out: String,
    /// The seat's file.
    seat: Shared,
    /// What reads the moves: each FILE as the searcher on it would.
    files: Vec<Searcher>,
    /// Card tables: our file's reading blurred over their groups.
    like: Vec<Abstraction>,
    /// Reads the flop and the turn by a solve.
    solver: Option<Searcher>,
    five: Five,
    players: u64,
    seed: u64,
    hands: u64,
}

impl Job {
    /// The moves of `seat` before the river that starts at `start`: their names, and the chances by the player and by each file, and by the solve. A move that the solve can't read our file reads.
    fn river(&self, start: &State, seat: usize, agent: &Agent, deal: u64) -> (Vec<Value>, u32, Vec<f32>) {
        let hands = Hands::on(start.board());
        let told = Weak::new(agent.clone(), 64, arena::mix(self.seed, deal));
        let own = |before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]| match &self.five {
            Five::Strong(s) => s.action_prob_for_range(before, action, hands, out),
            Five::Weak(_) => out.copy_from_slice(&told.chances(before, action, hands, &vec![1.0; hands.len()])),
        };
        let mut theirs = Moves::of(start, seat, &self.files[0], &own, &self.files[1..]);
        let solved = self.solver.as_ref().map_or(0, |s| theirs.solve(&s.beside(None), HERO));
        // How strong each hand is at the river: the share of all hands it beats, a tie counting half.
        let ranks: Vec<_> = hands.list.iter().map(|h| h.iter().chain(start.board()).fold(eval::Hand::new(), |x, &c| x.add(eval::Card::from_index(c).expect("a card"))).eval()).collect();
        let mut sorted = ranks.clone();
        sorted.sort_unstable();
        let below = |r| (sorted.partition_point(|x| x < r) + sorted.partition_point(|x| x <= r)) as f32 / 2.0 / sorted.len() as f32;
        let mut rows: Vec<f32> = ranks.iter().map(below).collect();
        for m in &theirs.list {
            let like: Vec<Vec<f64>> = self.like.iter().map(|g| regroup(&m.ours, &start.board()[..m.board], g)).collect();
            let solve = self.solver.as_ref().map(|_| m.solve.as_ref().unwrap_or(&m.ours));
            for p in [&m.truth, &m.ours].into_iter().chain(&m.library).chain(&like).chain(solve) {
                rows.extend(hands.combos.iter().map(|&c| p[c] as f32));
            }
        }
        (theirs.list.iter().map(|m| json!(m.names.map(|n| NAMES[n]))).collect(), solved, rows)
    }

    fn row(&self, number: u64) -> Result<Value, String> {
        let agents = match &self.five {
            Five::Weak(kind) => table(*kind, self.players, number)?,
            Five::Strong(s) => vec![search::play::strategy_agent("strong", Arc::clone(s)); 5],
        };
        let files: Vec<_> = self.files.iter().map(|f| |b: &PublicState<'_>, a: Action, h: &[[Card; 2]], out: &mut [f64]| f.read(b, a, h, out)).collect();
        let files: Vec<&Reader<'_>> = files.iter().map(|f| f as &Reader<'_>).collect();
        let (mut rivers, mut others, mut all) = (Vec::new(), Vec::new(), Vec::new());
        for deal in number * self.hands..(number + 1) * self.hands {
            let (start, end) = whole(&self.seat, &agents, self.seed, deal, false);
            for seat in (0..end.num_players()).filter(|&s| s != HERO) {
                for (names, logs) in foretold(&end, seat, &self.seat, &files) {
                    let logs: Vec<f64> = logs.iter().map(|x| (x * 1e3).round() / 1e3).collect();
                    others.push(json!([deal, seat, names[0], names[1], logs]));
                }
            }
            let Some(start) = start else { continue };
            let Some(two) = RoundRoot::at(&PublicState::new(&start), Street::River).and_then(|r| r.heads_up()) else { continue };
            let other = two[(two[0] == HERO) as usize];
            let (moves, solved, rows) = self.river(&start, other, &agents[other - 1], deal);
            rivers.push(json!({"deal": deal, "seat": other, "pot": start.pot(), "board": start.board(), "moves": moves, "solved": solved, "at": all.len()}));
            all.extend(rows);
        }
        let bytes: Vec<u8> = all.iter().flat_map(|x| x.to_le_bytes()).collect();
        std::fs::File::create(Path::new(&self.out).join(format!("{number}.f32"))).and_then(|mut f| f.write_all(&bytes)).map_err(|e| e.to_string())?;
        Ok(json!({"number": number, "hands": self.hands, "rivers": rivers, "others": others}))
    }
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [out, table, seed, first, count, hands, threads, files @ ..] = args.as_slice() else {
        return Err("readings OUT TABLE SEED FIRST COUNT HANDS THREADS FILE [FILE...] [like:CARD_TABLES...] [solver:OPTIONS]".into());
    };
    let number = |x: &String| x.parse::<u64>().map_err(|_| format!("{x}: not a number"));
    let open = |options: &str, f: &String| Ok::<_, String>(search::agents::over_reader(&format!("over:{options}@{f}")).ok_or("no searcher")??.0.beside(None));
    let (solver, files) = match files {
        [files @ .., last] if last.starts_with("solver:") => (Some(open(&last["solver:".len()..], files.first().ok_or("at least the seat's file")?)?), files),
        _ => (None, files),
    };
    let (like, files): (Vec<&String>, Vec<&String>) = files.iter().partition(|f| f.starts_with("like:"));
    let like = like.iter().map(|f| Abstraction::load(Path::new(&f["like:".len()..])).map_err(|e| format!("{f}: {e}"))).collect::<Result<Vec<_>, String>>()?;
    let files = files.iter().map(|f| open("streets=river", f)).collect::<Result<Vec<_>, String>>()?;
    let mine = Arc::clone(files.first().ok_or("at least the seat's file")?.base());
    let (kind, players) = match table.split_once(':') {
        Some((kind, players)) if kind != "strong" => (kind, number(&players.to_string())?),
        _ => (table.as_str(), number(seed)?),
    };
    let five = match table.strip_prefix("strong:") {
        Some("same") => Five::Strong(Arc::clone(&mine)),
        Some(name) => Five::Strong(search::agents::strategy(name)?.strategy),
        None => Five::Weak(Kind::named(kind).ok_or(format!("no kind is called {kind}"))?),
    };
    std::fs::create_dir_all(out).map_err(|e| e.to_string())?;
    let job = Job { out: out.clone(), seat: mine, files, like, solver, five, players, seed: number(seed)?, hands: number(hands)? };
    let (first, count) = (number(first)?, number(count)?);
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number(threads)? as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).try_for_each(|n| {
            println!("{}", job.row(n)?);
            Ok(())
        })
    })
}
