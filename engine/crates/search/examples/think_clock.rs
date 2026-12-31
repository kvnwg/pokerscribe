//! The clock of a searcher ([`search::over`]), and whether a faster one still answers the same
//! (`docs/research/runs/search_speed/README.md`).
//!
//! think_clock spots NAME SEED HANDS OUT.jsonl [ANTE]
//!     hands of six copies of NAME's file, 100 big blinds deep, in which the seat we look at comes to a decision of a searched round.
//!     The file makes every move, so the hands don't depend on the searcher
//! think_clock crowds NAME SEED HANDS OUT.jsonl [ANTE]
//!     the same with a decision after the flop in a round that began with three or more in, for `adviser-many=`; `play` then asks at these alone
//! think_clock play NAME HANDS.jsonl OUT.bin FIRST COUNT THREADS
//!     the searcher asked at every decision of its seat, in their order, one JSON line of clocks a decision, and its answers for
//!     every hand it could hold in OUT.bin. OUT.bin `-`: the clocks alone, for one with `adviser=`, which plays every hand out by itself
//! think_clock compare ONE.bin OTHER.bin
//!     how far apart two such files are
//!
//! NAME: `over:OPTIONS@blueprint:FILE?...`.
use std::io::{BufRead, Write};
use std::time::Instant;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, State, Street};
use rayon::prelude::*;
use search::cards::{blocked, card_mask, combo_cards, NUM_COMBOS};
use search::table::RoundRoot;
use serde_json::{json, Value};

type Searcher = search::over::Over<dyn Strategy + Send + Sync>;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let word = |i: usize| a.get(i).unwrap_or_else(|| panic!("argument {i} is missing")).as_str();
    match word(0) {
        "spots" | "crowds" => spots(word(1), word(2).parse().unwrap(), word(3).parse().unwrap(), word(4), word(0) == "crowds"),
        "play" => play(word(1), word(2), word(3), word(4).parse().unwrap(), word(5).parse().unwrap(), word(6).parse().unwrap()),
        "compare" => compare(word(1), word(2)),
        other => panic!("{other}: spots, crowds, play or compare"),
    }
}

fn open(name: &str) -> (std::sync::Arc<Searcher>, i64) {
    let (over, ante) = search::agents::over_reader(name).expect("a searcher's name").unwrap();
    (over, ante as i64)
}

fn table(ante: i64, hand: u64) -> Config {
    Config::new(&[10_000; 6], 50, 100, ante as _, (hand % 6) as usize).unwrap()
}

fn mix(seed: u64, hand: u64) -> u64 {
    (seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) ^ hand).wrapping_mul(0xBF58_476D_1CE4_E5B9).rotate_left(31).wrapping_mul(0x94D0_49BB_1331_11EB)
}

fn code(a: Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "x".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(to) => format!("r{to}"),
    }
}

fn read(s: &str) -> Action {
    match s {
        "f" => Action::Fold,
        "x" => Action::Check,
        "c" => Action::Call,
        r => Action::RaiseTo(r[1..].parse().unwrap()),
    }
}

/// A decision after the flop in a round that two players started.
fn thinks(state: &State) -> bool {
    let public = PublicState::new(state);
    state.street() != Street::Preflop && RoundRoot::at(&public, state.street()).is_some_and(|r| r.heads_up().is_some())
}

/// A decision after the flop in a round that three or more started.
fn crowd(state: &State) -> bool {
    let public = PublicState::new(state);
    state.street() != Street::Preflop && RoundRoot::at(&public, state.street()).is_some_and(|r| r.seats.len() > 2)
}

fn spots(name: &str, seed: u64, hands: usize, out: &str, crowds: bool) {
    let (over, ante) = open(name);
    let mut file = std::io::BufWriter::new(std::fs::File::create(out).unwrap());
    let (mut kept, mut hand) = (0, 0u64);
    while kept < hands {
        let (cards, hero) = (mix(seed, hand), (hand / 6 % 6) as usize);
        let mut state = State::from_seed(&table(ante, hand), cards);
        let mut dice = nlhe::Rng::new(mix(seed ^ 77, hand));
        let (mut moves, mut asked) = (Vec::new(), 0);
        while let Some(seat) = state.current_player() {
            asked += (seat == hero && if crowds { crowd(&state) } else { thinks(&state) }) as usize;
            let mut probs = ActionProbs::new();
            over.base().action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
            let mut u = (dice.next_u64() >> 11) as f64 / (1u64 << 53) as f64 * probs.total();
            let mut action = probs.as_slice()[0].0;
            for &(a, p) in probs.as_slice().iter().filter(|(_, p)| *p > 0.0) {
                action = a;
                u -= p;
                if u < 0.0 {
                    break;
                }
            }
            moves.push(code(action));
            state.apply(action).unwrap();
        }
        if asked > 0 {
            let mut line = json!({"hand": hand, "cards": cards, "hero": hero, "asked": asked, "moves": moves});
            if crowds {
                line["crowds"] = json!(true);
            }
            writeln!(file, "{line}").unwrap();
            kept += 1;
        }
        hand += 1;
    }
    eprintln!("{kept} hands of {hand} dealt");
}

/// Every hand's chances at a decision: the moves anybody makes there, then a row a hand.
fn answers(over: &Searcher, state: &State) -> (Vec<Action>, Vec<f32>) {
    let (public, mask) = (PublicState::new(state), card_mask(state.board()));
    let rows: Vec<Option<ActionProbs>> = (0..NUM_COMBOS)
        .map(|c| {
            (!blocked(c, mask)).then(|| {
                let mut probs = ActionProbs::new();
                over.action_probs(&public, combo_cards(c), &mut probs);
                probs
            })
        })
        .collect();
    let mut moves: Vec<Action> = Vec::new();
    for (a, _) in rows.iter().flatten().flat_map(|r| r.as_slice()) {
        if !moves.contains(a) {
            moves.push(*a);
        }
    }
    moves.sort_by_key(|a| match a {
        Action::Fold => (0, 0),
        Action::Check => (1, 0),
        Action::Call => (2, 0),
        Action::RaiseTo(to) => (3, *to as i64),
    });
    let of = |r: &Option<ActionProbs>| moves.iter().map(|&a| r.as_ref().map_or(0.0, |r| r.prob(a) as f32)).collect::<Vec<_>>();
    let values = rows.iter().flat_map(of).collect();
    (moves, values)
}

fn play(name: &str, hands: &str, out: &str, first: usize, count: usize, threads: usize) {
    let (over, ante) = open(name);
    let lines: Vec<Value> = std::io::BufReader::new(std::fs::File::open(hands).unwrap())
        .lines()
        .skip(first)
        .take(count)
        .map(|l| serde_json::from_str(&l.unwrap()).unwrap())
        .collect();
    let pool = rayon::ThreadPoolBuilder::new().num_threads(threads).build().unwrap();
    let done: Vec<Vec<u8>> = pool.install(|| {
        lines
            .par_iter()
            .with_max_len(1)
            .map(|line| {
                let me = over.beside(None);
                let (hand, hero) = (line["hand"].as_u64().unwrap(), line["hero"].as_u64().unwrap() as usize);
                let mut state = State::from_seed(&table(ante, hand), line["cards"].as_u64().unwrap());
                let mut bytes = Vec::new();
                let here = if line["crowds"] == true { crowd } else { thinks };
                for (k, m) in line["moves"].as_array().unwrap().iter().enumerate() {
                    if state.current_player() == Some(hero) && here(&state) {
                        let (before, agreed) = (me.counts(), || me.adviser().map_or(0, |a| a.counts().agreed));
                        let had = agreed();
                        let mut probs = ActionProbs::new();
                        let t = Instant::now();
                        me.action_probs(&PublicState::new(&state), state.hole_cards(hero), &mut probs);
                        let ms = t.elapsed().as_secs_f64() * 1000.0;
                        let after = me.counts();
                        println!("{}", json!({"hand": hand, "at": k, "street": state.street().index(), "ms": ms, "solves": after.solves - before.solves,
                            "searched": after.searched - before.searched, "agreed": agreed() - had}));
                        if out == "-" {
                            state.apply(read(m.as_str().unwrap())).unwrap();
                            continue;
                        }
                        let (moves, rows) = answers(&me, &state);
                        let head = json!({"hand": hand, "at": k, "street": state.street().index(), "moves": moves.iter().map(|&a| code(a)).collect::<Vec<_>>()}).to_string();
                        bytes.extend((head.len() as u32).to_le_bytes());
                        bytes.extend(head.as_bytes());
                        bytes.extend(rows.iter().flat_map(|x| x.to_le_bytes()));
                    }
                    state.apply(read(m.as_str().unwrap())).unwrap();
                }
                bytes
            })
            .collect()
    });
    if out != "-" {
        std::fs::write(out, done.concat()).unwrap();
    }
}

fn load(path: &str) -> Vec<(Value, Vec<f32>)> {
    let (bytes, mut at, mut out) = (std::fs::read(path).unwrap(), 0, Vec::new());
    while at < bytes.len() {
        let n = u32::from_le_bytes(bytes[at..at + 4].try_into().unwrap()) as usize;
        let head: Value = serde_json::from_slice(&bytes[at + 4..at + 4 + n]).unwrap();
        at += 4 + n;
        let size = 4 * NUM_COMBOS * head["moves"].as_array().unwrap().len();
        out.push((head, bytes[at..at + size].chunks_exact(4).map(|x| f32::from_le_bytes(x.try_into().unwrap())).collect()));
        at += size;
    }
    out
}

fn compare(one: &str, other: &str) {
    let (a, b) = (load(one), load(other));
    assert_eq!(a.len(), b.len(), "not the same decisions");
    let (mut same, mut far, mut sum, mut rows) = (0, 0.0f64, 0.0, 0usize);
    for ((ha, xa), (hb, xb)) in a.iter().zip(&b) {
        assert_eq!((&ha["hand"], &ha["at"]), (&hb["hand"], &hb["at"]));
        if ha["moves"] == hb["moves"] && xa.iter().zip(xb).all(|(x, y)| x.to_bits() == y.to_bits()) {
            same += 1;
        }
        let of = |h: &Value, x: &[f32], c: usize, m: &Value| {
            let ms = h["moves"].as_array().unwrap();
            ms.iter().position(|y| y == m).map_or(0.0, |i| x[c * ms.len() + i] as f64)
        };
        let mut all: Vec<&Value> = ha["moves"].as_array().unwrap().iter().collect();
        all.extend(hb["moves"].as_array().unwrap().iter().filter(|m| !ha["moves"].as_array().unwrap().contains(m)));
        let mut worst = 0.0f64;
        for c in 0..NUM_COMBOS {
            let d = 0.5 * all.iter().map(|m| (of(ha, xa, c, m) - of(hb, xb, c, m)).abs()).sum::<f64>();
            (worst, sum, rows) = (worst.max(d), sum + d, rows + 1);
        }
        far = far.max(worst);
        if worst > 0.0 {
            println!("{}", json!({"hand": ha["hand"], "at": ha["at"], "street": ha["street"], "farthest": worst}));
        }
    }
    println!("{} decisions, {same} the same to the last bit; the farthest hand moved {far:.6} of its play, on average {:.2e}", a.len(), sum / rows as f64);
}
