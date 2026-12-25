//! Is the council that the fakers' programs rebuild from notes on paper (`warm`, `strike`) the very council that sits at the table? On a real file and
//! with any words, also those of a trial. **Run it before a version is tested against fakers**, whenever the version's words are new.
//!
//! ```text
//! paper --file 'FILE?tables=DIR&map=1' --council 'salt=1&home=seat&agree=off&pull=1:1:0.03' --weak formula|amateur|learned|limps:N|calls|...
//!       --tables N --seed N [--sessions N] [--after 3,10,40,150] [--threads 4]
//! ```
//!
//! Five councils sit with somebody who acts weak (as in `warm`). After each number of hands of `--after` their notes are written down and read back, and
//! every council's move in the next hand is made again from the paper. It ends with an error if one of them differs. Beside it: how many would, if the
//! paper held neither the hands counted nor the fitted models, as before 25 December 2026, and for a council that knows nobody.

use std::collections::HashMap;
use std::sync::Arc;

use arena::{Agent, Player, SessionConfig};
use council::agent::{agent, Named};

#[path = "../tests/common/paper.rs"]
mod paper;
#[path = "players/mod.rs"]
mod players;
use players::{Acts, How, Weak};

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, tables) = (number("seed", "0"), number("tables", "0"));
    assert!([1_317_111..=1_317_200, 1_317_781..=1_317_800, 1_317_881..=1_317_980].iter().any(|x| x.contains(&seed)), "--seed: one of the council's");
    assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
    let (kind, acts) = (exam::Kind::named(get("weak", "")), How::named(get("weak", "")));
    assert!(kind.is_some() || acts.is_some(), "--weak: one of the exam's kinds, or somebody who acts");
    let after: Vec<u32> = get("after", "3,10,40,150").split(',').map(|x| x.parse().expect("--after: numbers")).collect();
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let name = |options: &str| format!("{}{sep}{options}", get("file", ""));
    let council = Arc::new(Named::open_on_trial(&name(get("council", ""))).unwrap_or_else(|e| panic!("{e}")));
    assert!(council.remembers(), "a council without notes has nothing on paper");
    let plain = Arc::new(Named::open_on_trial(&name("kinds=none&notes=off&gate=off")).expect("the file"));
    let plain = agent("plain", plain);
    let weak = Agent::new("weak", move || match (kind, acts) {
        (Some(kind), _) => Box::new(Weak { kind, tables, now: None }) as Box<dyn Player>,
        (_, Some((how, until))) => Box::new(Acts::new(plain.player(), how, until)),
        _ => unreachable!("checked above"),
    });
    let config = SessionConfig {
        hands: after.iter().max().expect("--after") + 1,
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "20"))
    };
    let from = std::time::Instant::now();
    let x = paper::compare(&council, weak, &config, &after);
    println!(
        "{} | {}: {} moves, {} differ from the table's; without the hands and the fitted models {}, knowing nobody {}; {:.0} s",
        get("council", ""),
        get("weak", ""),
        x.moves,
        x.other,
        x.other_without,
        x.other_nobody,
        from.elapsed().as_secs_f64()
    );
    assert_eq!(x.other, 0, "the council on paper isn't the one at the table");
}
