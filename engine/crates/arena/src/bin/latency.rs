//! `latency`: decision sets and deadline-guarded timing for the arena's own bots and the
//! test bots (`arena::latency::cli` has the commands). Heavier agents (the search agent,
//! the blueprints) are timed through the search crate's `search latency`, which uses the
//! same commands.

use arena::bots;
use arena::latency::{cli, testbots};

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let Some(cmd) = args.first() else {
        eprintln!(
            "latency record|run|hardest --option value ... (see arena/README.md, \"Latency\")"
        );
        std::process::exit(2);
    };
    let resolve = |name: &str| {
        bots::builtin(name)
            .or_else(|| testbots::by_name(name))
            .map(|a| (a, 0.0))
            .ok_or_else(|| format!("unknown agent {name:?}"))
    };
    let result = cli::parse(&args[1..]).and_then(|opts| cli::main(cmd, &opts, &resolve));
    if let Err(e) = result {
        eprintln!("latency: {e}");
        std::process::exit(1);
    }
}
