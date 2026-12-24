//! Makes the small bot for the play table, in one go: the card groups, the training, the strategy file.
//!
//! The same steps as `abstraction-build build` and `blueprint train` (the card groups were compared byte for byte, 24 December 2026), without a
//! checkpoint: the trainer's own would take 1.9 GB on the disk, twice while it is being saved, and the owner's laptop has
//! about 3 GB free. A run that is stopped starts again from nothing; it takes minutes.
//!
//! ```text
//! small-bot DIR [--rounds 6000000] [--threads N] [--seed 1317702] [--groups 10] [--also N,N]
//! ```
//!
//! DIR gets `strategy.bps` and the folder `tables`; the file is written last, under another name first, so a DIR with a
//! `strategy.bps` in it is whole. `--also` writes `strategy-N.bps` on the way, for measuring.

use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};

use abstraction::builder::{self, NextEquity, NextLabels, Settings};
use abstraction::table::{Feature, Street};
use blueprint::{TableRun, TableSpec};
use cfr::Solver;

type Outcome<T> = Result<T, Box<dyn std::error::Error>>;

/// The card groups of the stranger in the council's lab: by the hand's chance to win only.
fn card_groups(out: &Path, groups: u32, seed: u64) -> Outcome<()> {
    let mut settings = Settings::new(groups);
    settings.seed = seed;
    settings.river.feature = Feature::Equity;
    settings.turn.feature = Feature::EquityBins { bins: 50 };
    std::fs::create_dir_all(out)?;
    let deck = settings.deck();
    let equity = builder::river_equity(deck);
    let (river, _) = builder::build_river(&equity, &settings.river, seed);
    river.save(&out.join(Street::River.file_name()))?;
    drop(river);
    println!("  river done");
    let next = NextLabels::EquityBins { equity: &equity, bins: 50 };
    let (turn, _, turn_equity) =
        builder::build_histogram_street(deck, Street::Turn, &next, &NextEquity::River(&equity), &settings.turn, seed);
    turn.save(&out.join(Street::Turn.file_name()))?;
    println!("  turn done");
    let (flop, _, _) = builder::build_histogram_street(
        deck,
        Street::Flop,
        &NextLabels::Table(&turn),
        &NextEquity::Later(&turn_equity),
        &settings.flop,
        seed,
    );
    flop.save(&out.join(Street::Flop.file_name()))?;
    println!("  flop done");
    Ok(())
}

fn thousands(n: u64) -> String {
    let digits = n.to_string();
    let groups: Vec<&str> = digits.as_bytes().rchunks(3).rev().map(|c| std::str::from_utf8(c).expect("digits")).collect();
    groups.join(",")
}

fn save(run: &TableRun, seconds: f64, name: &str) -> Outcome<u64> {
    use blueprint::RunSpec;
    let export = run.spec.export(&run.solver, run.buckets.info().clone(), seconds);
    let part = format!("{name}.part");
    let bytes = export.file.save(Path::new(&part))?;
    std::fs::rename(&part, name)?;
    Ok(bytes)
}

fn work() -> Outcome<()> {
    let mut args = std::env::args().skip(1);
    let dir = PathBuf::from(args.next().ok_or("small-bot DIR [--rounds N] [--threads N] [--seed N] [--groups N] [--also N,N]")?);
    let threads = std::thread::available_parallelism().map_or(4, |n| n.get());
    let (mut rounds, mut threads, mut seed, mut groups, mut also) = (6_000_000, threads, 1_317_702u64, 10u32, vec![]);
    while let Some(option) = args.next() {
        let value = args.next().ok_or(format!("{option} needs a value"))?;
        match option.as_str() {
            "--rounds" => rounds = value.parse()?,
            "--threads" => threads = value.parse()?,
            "--seed" => seed = value.parse()?,
            "--groups" => groups = value.parse()?,
            "--also" => also = value.split(',').map(str::parse).collect::<Result<Vec<u64>, _>>()?,
            other => return Err(format!("unknown option {other}").into()),
        }
    }
    std::fs::create_dir_all(&dir)?;
    // From here every name is short: the file remembers where its card groups were, and no path of this computer.
    std::env::set_current_dir(&dir)?;
    let started = Instant::now();
    if blueprint::Buckets::load(Path::new("tables")).is_err() {
        println!("1 of 2: sorting all poker hands into {groups} groups a street");
        card_groups(Path::new("tables"), groups, 1_317_701)?;
    }
    println!("2 of 2: the bot plays {} rounds against itself, on {threads} threads", thousands(rounds));
    let spec: TableSpec = serde_json::from_value(serde_json::json!({
        "players": 6, "stack_bb": 100, "menu": "six-lean", "abstraction": "tables",
        "training": {"seed": seed, "threads": threads, "compact_scale": 100.0, "regret_floor": -3_100_000.0,
                     "linear": [20_000, 800_000], "dense": {}, "every_hand": true},
    }))?;
    let mut run = TableRun::open(spec, Path::new("training"))?;
    let training = Instant::now();
    also.retain(|&n| n < rounds);
    also.sort_unstable();
    loop {
        let done = run.solver.iterations();
        let next = also.iter().copied().find(|&n| n > done).unwrap_or(rounds);
        let leg = run.solver.train_for(next, Duration::from_secs(20));
        let (done, seconds) = (run.solver.iterations(), training.elapsed().as_secs_f64());
        let left = seconds / done.max(1) as f64 * (rounds - done.min(rounds)) as f64;
        let left = match (left / 60.0).ceil() as u64 {
            0 => "done".to_string(),
            1 => "about a minute left".to_string(),
            n => format!("about {n} minutes left"),
        };
        println!("  {} rounds, {left}", thousands(done));
        if leg.is_some() {
            if done >= rounds {
                break;
            }
            save(&run, seconds, &format!("strategy-{done}.bps"))?;
        }
    }
    let bytes = save(&run, training.elapsed().as_secs_f64(), "strategy.bps")?;
    std::fs::remove_dir_all("training")?;
    println!("Done in {:.0} minutes. The bot takes {} MB.", (started.elapsed().as_secs_f64() / 60.0).ceil(), bytes / 1_000_000);
    Ok(())
}

fn main() {
    if let Err(e) = work() {
        eprintln!("small-bot: {e}");
        std::process::exit(1);
    }
}
