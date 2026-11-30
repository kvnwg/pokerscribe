//! The flop leaves' public belief states, kept from the agent's own flop solves (Phase 9's
//! harvest, `docs/research/runs/phase9/README.md`, section 2).
//!
//! With a [`HarvestSink`] on a [`crate::SearchAgent`], each flop solve it runs keeps both
//! players' reaches at every leaf (an end of the flop with chips behind) at one iteration
//! of the solve, drawn uniformly from those run (as ReBeL samples a random iteration: a
//! network at the leaves is asked at every iteration, not only with the final ranges). The
//! draw's seed is the sink's seed mixed with the solve's key, so a solve keeps the same
//! iteration whichever thread runs it and whenever. A solve run twice (one the cache
//! forgot) gives the same records; [`HarvestSink::take_sorted`] keeps one of each.
//!
//! A record ([`Pbs`]) holds what the data job needs to rebuild the leaf (the table, every
//! action of the hand up to the leaf, the flop) and both players' ranges there over the
//! 1,326 combos, scaled to a largest weight of 1. Records are written in fixed-size binary
//! form ([`Pbs::write`], [`PBS_BYTES`]); `crate::netdata` reads them for `tools/valuenet`.

use std::io::{Read, Write};
use std::sync::Mutex;

use nlhe::{Action, Card, Config, State};

use crate::cards::NUM_COMBOS;
use crate::leaf::{fnv, FNV_START};

/// Actions a record has room for (every action of a hand up to the end of its flop).
pub const MAX_ACTIONS: usize = 48;

/// Where a state came from.
pub const SOURCE_HARVESTED: u8 = 0;
pub const SOURCE_RANDOM: u8 = 1;
/// Which set it is in.
pub const SET_TRAIN: u8 = 0;
pub const SET_TEST: u8 = 1;
/// The searcher of a random state (there is none).
pub const NO_SEARCHER: u8 = 255;

/// One public belief state at the end of a flop's betting.
#[derive(Clone, Debug, PartialEq)]
pub struct Pbs {
    /// Its number in the data job's list (0 until it has one).
    pub index: u32,
    /// The seed of the run that made it (a harvest's or a random run's): with `index`, it
    /// draws the example's turn card.
    pub origin: u32,
    /// [`SET_TRAIN`] or [`SET_TEST`].
    pub set: u8,
    pub source: u8,
    /// The player who searched (0 out of position), for harvested states.
    pub searcher: u8,
    pub flop: [Card; 3],
    /// The table: starting stacks by seat, blinds, ante, button.
    pub stacks: [u32; 2],
    pub small_blind: u32,
    pub big_blind: u32,
    pub ante: u32,
    pub button: u8,
    /// Every action of the hand up to the leaf.
    pub actions: Vec<Action>,
    /// The pot at the leaf and what each player has behind (the smaller stack).
    pub pot: f32,
    pub behind: f32,
    /// The blueprint's abstract turn start for the leaf (-1 when it has none): where the
    /// leaf tables value it.
    pub node: i32,
    /// The solve's iteration the reaches are from, and its iterations in all.
    pub iteration: u32,
    pub iterations: u32,
    /// A hash of the solve's key and the leaf, for sorting and for duplicates.
    pub key: u64,
    /// Both players' ranges over the 1,326 combos (0 out of position), largest 1.
    pub ranges: [Vec<f32>; 2],
}

/// Bytes of one record.
pub const PBS_BYTES: usize = 4 + 4 + 1 + 1 + 1 + 3 + 1 + 4 * 2 + 4 * 3 + 1 + 3 + 4 * MAX_ACTIONS + 4 * 2 + 4 * 3 + 8 + 4 * 2 * NUM_COMBOS;

fn action_code(a: Action) -> i32 {
    match a {
        Action::Fold => -1,
        Action::Check => -2,
        Action::Call => -3,
        Action::RaiseTo(x) => x as i32,
    }
}

fn code_action(x: i32) -> Option<Action> {
    match x {
        -1 => Some(Action::Fold),
        -2 => Some(Action::Check),
        -3 => Some(Action::Call),
        x if x > 0 => Some(Action::RaiseTo(x as u32)),
        _ => None,
    }
}

impl Pbs {
    /// The pot as a share of all the chips in play.
    pub fn pot_share(&self) -> f64 {
        self.pot as f64 / (self.pot as f64 + 2.0 * self.behind as f64)
    }

    pub fn config(&self) -> Config {
        Config::new(
            &self.stacks,
            self.small_blind,
            self.big_blind,
            self.ante,
            self.button as usize,
        )
        .expect("a record's table is valid")
    }

    /// The state at the leaf (the start of the turn) on `board` (the flop, or the flop and
    /// the turn card), made-up hole cards.
    pub fn state(&self, board: &[Card]) -> State {
        crate::real::rebuild_actions(&self.config(), &self.actions, board)
    }

    pub fn write(&self, out: &mut Vec<u8>) {
        let start = out.len();
        out.extend_from_slice(&self.index.to_le_bytes());
        out.extend_from_slice(&self.origin.to_le_bytes());
        out.push(self.set);
        out.push(self.source);
        out.push(self.searcher);
        out.extend_from_slice(&self.flop);
        assert!(self.actions.len() <= MAX_ACTIONS, "a hand of {} actions", self.actions.len());
        out.push(self.actions.len() as u8);
        for s in self.stacks {
            out.extend_from_slice(&s.to_le_bytes());
        }
        for x in [self.small_blind, self.big_blind, self.ante] {
            out.extend_from_slice(&x.to_le_bytes());
        }
        out.push(self.button);
        out.extend_from_slice(&[0, 0, 0]);
        for k in 0..MAX_ACTIONS {
            let x = self.actions.get(k).map_or(0, |&a| action_code(a));
            out.extend_from_slice(&x.to_le_bytes());
        }
        out.extend_from_slice(&self.pot.to_le_bytes());
        out.extend_from_slice(&self.behind.to_le_bytes());
        out.extend_from_slice(&self.node.to_le_bytes());
        out.extend_from_slice(&self.iteration.to_le_bytes());
        out.extend_from_slice(&self.iterations.to_le_bytes());
        out.extend_from_slice(&self.key.to_le_bytes());
        for r in &self.ranges {
            assert_eq!(r.len(), NUM_COMBOS);
            for x in r {
                out.extend_from_slice(&x.to_le_bytes());
            }
        }
        debug_assert_eq!(out.len() - start, PBS_BYTES);
    }

    pub fn read(b: &[u8]) -> Result<Pbs, String> {
        if b.len() != PBS_BYTES {
            return Err(format!("a record of {} bytes, not {PBS_BYTES}", b.len()));
        }
        let mut at = 0;
        let mut take = |n: usize| {
            let s = &b[at..at + n];
            at += n;
            s
        };
        let u32_ = |s: &[u8]| u32::from_le_bytes(s.try_into().unwrap());
        let index = u32_(take(4));
        let origin = u32_(take(4));
        let set = take(1)[0];
        let source = take(1)[0];
        let searcher = take(1)[0];
        let flop: [u8; 3] = take(3).try_into().unwrap();
        let n = take(1)[0] as usize;
        let stacks = [u32_(take(4)), u32_(take(4))];
        let (small_blind, big_blind, ante) = (u32_(take(4)), u32_(take(4)), u32_(take(4)));
        let button = take(1)[0];
        take(3);
        let mut actions = Vec::with_capacity(n);
        for k in 0..MAX_ACTIONS {
            let x = i32::from_le_bytes(take(4).try_into().unwrap());
            if k < n {
                actions.push(code_action(x).ok_or_else(|| format!("action code {x}"))?);
            }
        }
        let pot = f32::from_le_bytes(take(4).try_into().unwrap());
        let behind = f32::from_le_bytes(take(4).try_into().unwrap());
        let node = i32::from_le_bytes(take(4).try_into().unwrap());
        let iteration = u32_(take(4));
        let iterations = u32_(take(4));
        let key = u64::from_le_bytes(take(8).try_into().unwrap());
        let mut ranges = [vec![0f32; NUM_COMBOS], vec![0f32; NUM_COMBOS]];
        for r in ranges.iter_mut() {
            for x in r.iter_mut() {
                *x = f32::from_le_bytes(take(4).try_into().unwrap());
            }
        }
        Ok(Pbs {
            index,
            origin,
            set,
            source,
            searcher,
            flop,
            stacks,
            small_blind,
            big_blind,
            ante,
            button,
            actions,
            pot,
            behind,
            node,
            iteration,
            iterations,
            key,
            ranges,
        })
    }
}

/// Where an agent's flop solves leave their records.
pub struct HarvestSink {
    pub seed: u64,
    records: Mutex<Vec<Pbs>>,
}

impl HarvestSink {
    pub fn new(seed: u64) -> HarvestSink {
        HarvestSink {
            seed,
            records: Mutex::new(Vec::new()),
        }
    }

    /// The draw's seed for the solve with key `key`.
    pub fn seed_for(&self, key: &str) -> u64 {
        crate::cards::mix(self.seed ^ fnv(FNV_START, key.as_bytes()))
    }

    pub fn push(&self, mut records: Vec<Pbs>) {
        self.records.lock().unwrap().append(&mut records);
    }

    /// Every record so far, sorted by key, one of each key; the sink is emptied.
    pub fn take_sorted(&self) -> Vec<Pbs> {
        let mut all = std::mem::take(&mut *self.records.lock().unwrap());
        all.sort_by(|a, b| a.key.cmp(&b.key));
        all.dedup_by(|a, b| a.key == b.key);
        all
    }
}

/// The records of a flop solve's harvest: for each leaf of `solve` (its [`StreetSolve::harvest`]),
/// the state at the leaf from `start_history` (the hand's actions before the flop) and the
/// leaf's path, `node` the blueprint's turn start there.
pub fn records(
    solve: &crate::StreetSolve,
    key: &str,
    searcher: usize,
    flop: &[Card],
    node: &dyn Fn(&State) -> Option<u32>,
) -> Vec<Pbs> {
    let Some(h) = &solve.harvest else {
        return Vec::new();
    };
    let mut out = Vec::with_capacity(h.ids.len());
    for (&id, reach) in h.ids.iter().zip(&h.reaches) {
        let n = &solve.tree.nodes[id];
        let state = &n.state;
        let ranges = [0, 1].map(|p| {
            let mut r = vec![0f32; NUM_COMBOS];
            let max = reach[p].iter().cloned().fold(0.0, f64::max);
            if max > 0.0 {
                for (&c, &x) in solve.combos[p].iter().zip(&reach[p]) {
                    r[c] = (x / max) as f32;
                }
            }
            r
        });
        let seats = solve.tree.seats;
        let stacks = state.starting_stacks();
        out.push(Pbs {
            index: 0,
            origin: 0,
            set: SET_TRAIN,
            source: SOURCE_HARVESTED,
            searcher: searcher as u8,
            flop: [flop[0], flop[1], flop[2]],
            stacks: [stacks[0], stacks[1]],
            small_blind: state.small_blind(),
            big_blind: state.big_blind(),
            ante: state.ante(),
            button: state.button() as u8,
            actions: state.history().iter().map(|m| m.action).collect(),
            pot: state.pot() as f32,
            behind: state.stacks()[seats[0]].min(state.stacks()[seats[1]]) as f32,
            node: node(state).map_or(-1, |d| d as i32),
            iteration: h.iteration,
            iterations: solve.iterations,
            key: fnv(FNV_START, format!("{key}#{id}").as_bytes()),
            ranges,
        });
    }
    out
}

/// A file of fixed-size records: an 8-byte name (`magic`), the count (u64), the records,
/// then the sha256 of all that as 64 hex digits. Written whole, then renamed. Returns the
/// checksum.
pub fn write_blob(
    path: &std::path::Path,
    magic: &[u8; 8],
    count: usize,
    records: &[u8],
) -> std::io::Result<String> {
    let mut body = Vec::with_capacity(16 + records.len() + 64);
    body.extend_from_slice(magic);
    body.extend_from_slice(&(count as u64).to_le_bytes());
    body.extend_from_slice(records);
    let sum = subgame::sha256::sha256_hex(&body);
    body.extend_from_slice(sum.as_bytes());
    let dir = path.parent().unwrap_or(std::path::Path::new("."));
    let name = path.file_name().and_then(|n| n.to_str()).expect("a file name");
    crate::leaf_job::write_atomic(dir, name, |f| f.write_all(&body))?;
    Ok(sum)
}

/// The records of a file [`write_blob`] wrote (`record` bytes each), its name, length and
/// checksum checked; and the checksum.
pub fn read_blob(
    path: &std::path::Path,
    magic: &[u8; 8],
    record: usize,
) -> Result<(Vec<u8>, String), String> {
    let name = path.display();
    let mut b = Vec::new();
    std::fs::File::open(path)
        .and_then(|mut f| f.read_to_end(&mut b))
        .map_err(|e| format!("{name}: {e}"))?;
    if b.len() < 16 + 64 || &b[..8] != magic {
        return Err(format!("{name}: not a {} file", String::from_utf8_lossy(&magic[..7])));
    }
    let n = u64::from_le_bytes(b[8..16].try_into().unwrap()) as usize;
    if b.len() != 16 + n * record + 64 {
        return Err(format!("{name}: {} bytes for {n} records", b.len()));
    }
    let (body, sum) = b.split_at(b.len() - 64);
    let want = subgame::sha256::sha256_hex(body);
    if want.as_bytes() != sum {
        return Err(format!("{name}: the checksum does not match"));
    }
    Ok((body[16..].to_vec(), want))
}

const PBS_MAGIC: &[u8; 8] = b"PSPBS01\n";

/// A file of records ([`write_blob`], `PSPBS01`). Returns its checksum.
pub fn write_file(path: &std::path::Path, records: &[Pbs]) -> std::io::Result<String> {
    let mut body = Vec::with_capacity(records.len() * PBS_BYTES);
    for r in records {
        r.write(&mut body);
    }
    write_blob(path, PBS_MAGIC, records.len(), &body)
}

/// Reads a file of records, checking its length and checksum.
pub fn read_file(path: &std::path::Path) -> Result<Vec<Pbs>, String> {
    let (body, _) = read_blob(path, PBS_MAGIC, PBS_BYTES)?;
    body.chunks_exact(PBS_BYTES)
        .map(Pbs::read)
        .collect::<Result<Vec<_>, _>>()
        .map_err(|e| format!("{}: {e}", path.display()))
}

/// The checksum a file of records ends with (checked).
pub fn file_sha256(path: &std::path::Path) -> Result<String, String> {
    read_blob(path, PBS_MAGIC, PBS_BYTES).map(|(_, sum)| sum)
}
