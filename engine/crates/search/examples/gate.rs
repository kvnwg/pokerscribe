//! Does the council take players like itself for somebody else? It sits with five players of one name and keeps its notes. For
//! every hand and player this counts how often it was at least 95% sure that the player isn't like its file, before the
//! hand. While somebody in a pot is taken for one of us it plays its own move, so at a table of copies this should be rare.
//! It also counts its decisions, and those at which the gate opened: everybody still in was surely unlike us, this hand included,
//! and had paid, if the council asks for that.
//!
//! ```text
//! gate --council 'council:FILE?...' --table NAME[,NAME...] --seed N --stream K [--sessions 20] [--hands 300] [--threads 4]
//! ```
//!
//! Every table of the list plays the same cards. A name of `--table` seats five of it. One line of JSON a table.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, SessionConfig};
use council::agent::{heard, Listener, Named};
use council::notes::GATE;
use search::agents::{agent, open_council};

/// Hands of a session between two readings.
const EVERY: u32 = 50;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let opts: HashMap<&str, &str> = args.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let number = |key: &str, or: u64| opts.get(key).map_or(or, |x| x.parse().unwrap_or_else(|_| panic!("--{key}: a number")));
    let name = opts["council"];
    let named = Named::parse(name.strip_prefix("council:").expect("--council council:FILE?...")).expect("a council");
    let council = Arc::new(open_council(&named).expect("it opens"));
    let kinds = council.library().len();
    let sure = (GATE / (1.0 - GATE)).ln();
    for table in opts["table"].split(',') {
        // By the hands of a session seen so far, in steps: how many players it was sure of, and how many it judged.
        let counts = Arc::new(Mutex::new(vec![(0u64, 0u64); 1 + (number("hands", 300) as u32 / EVERY) as usize]));
        let kept = Arc::clone(&counts);
        let listener: Listener = Arc::new(move |_, hands, _, notes| {
            let opened = notes.values().filter(|n| n.unlike_us(vec![0.0; kinds]) >= sure).count() as u64;
            let mut counts = kept.lock().expect("no thread has died");
            let at = &mut counts[(hands / EVERY) as usize];
            *at = (at.0 + opened, at.1 + notes.len() as u64);
        });
        let config = SessionConfig {
            hands: number("hands", 300) as u32,
            stack: 10_000,
            threads: number("threads", 4) as usize,
            ..SessionConfig::new(mix(number("seed", 0), number("stream", 0)), number("sessions", 20))
        };
        let other = agent(table, 0, &nlhe::Rake::NONE).unwrap_or_else(|e| panic!("{e}"));
        let arms: [Agent; 1] = [heard("council", Arc::clone(&council), Some(listener))];
        let before = council.acted();
        let rows = play_sessions(&config, &arms, &|_| vec![other.clone(); 5], &|_| {}).expect("a table");
        let counts = counts.lock().expect("no thread has died");
        let (opened, judged) = counts.iter().fold((0, 0), |a, b| (a.0 + b.0, a.1 + b.1));
        let acted = [0, 1].map(|i: usize| council.acted()[i] - before[i]);
        let by_hands: Vec<f64> = counts.iter().map(|x| x.0 as f64 / (x.1 as f64).max(1.0)).collect();
        println!(
            "{}",
            serde_json::json!({"table": table, "sessions": rows.len(), "illegal": rows.iter().map(|r| r.illegal[0]).sum::<u64>(), "judged": judged, "taken for others": opened as f64 / judged as f64, "by 50 hands": by_hands, "decisions": acted[0], "the gate opened": acted[1] as f64 / acted[0] as f64})
        );
    }
}
