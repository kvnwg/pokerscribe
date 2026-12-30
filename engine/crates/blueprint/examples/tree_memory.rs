//! How much memory the map of a table strategy file's tree takes in a program that opened it, without the file: the numbers of a file can be mapped, the
//! map of the tree can't (`docs/research/runs/stack_sizes/README.md`, "One set of notes, many books").
//!
//! ```text
//! tree_memory SPEC.json BLINDS       the spec of a training (its "spec" part, or the whole), at so many big blinds
//! ```
//!
//! One depth a run, so that nothing is left from another. The card groups aren't loaded; they take their files' size on top.

use abstract_game::Bucketer;
use blueprint::{build_table_game, FileGame, TableSpec};
use nlhe::{Card, Street};

/// As many groups as a real file has, and no cards behind them.
#[derive(Clone, Copy, Debug)]
struct Groups;

impl Bucketer for Groups {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 200 }
    }
    fn bucket(&self, _: [Card; 2], _: &[Card]) -> u64 {
        0
    }
}

/// This program's own memory now and at its most, in GB.
fn memory() -> [f64; 2] {
    let status = std::fs::read_to_string("/proc/self/status").expect("Linux");
    ["RssAnon:", "VmHWM:"].map(|what| {
        let line = status.lines().find_map(|x| x.strip_prefix(what)).expect("a line of the status");
        line.split_whitespace().next().and_then(|x| x.parse::<f64>().ok()).expect("a number") / 1048576.0
    })
}

fn spec_in(json: &serde_json::Value) -> Option<&serde_json::Value> {
    if json.get("stack_bb").is_some() && json.get("menu").is_some() {
        return Some(json);
    }
    match json {
        serde_json::Value::Object(parts) => parts.values().find_map(spec_in),
        _ => None,
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [path, blinds] = &args[..] else { panic!("tree_memory SPEC.json BLINDS") };
    let text = std::fs::read_to_string(path).expect("the spec");
    let json: serde_json::Value = serde_json::from_str(&text).expect("JSON");
    let mut spec = TableSpec::from_json(&spec_in(&json).expect("a spec with a menu").to_string()).expect("a table's spec");
    spec.stack_bb = blinds.parse().expect("big blinds");
    let before = memory()[0];
    let game = build_table_game(&spec, Groups).expect("the tree");
    let layout = game.layout();
    let [now, most] = memory();
    println!("{path} at {blinds} blinds: {:.2} billion numbers at 200 card groups; the map takes {:.2} GB, {most:.2} GB while it is built", layout.slots() as f64 / 1e9, now - before);
}
