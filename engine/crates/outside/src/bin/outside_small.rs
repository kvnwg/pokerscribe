//! The outside bot's file in a seventh of the room (`outside::plcp::small`).
//!
//! `outside-small make OLD NEW TABLES [THREADS]`: writes the strategy of the bot's file OLD, kept by line, to NEW.
//! OLD is read twice from front to back; `"|COMMAND"` reads what a command prints instead of a file, so that OLD
//! need not be on the disk. TABLES is the folder of its card groups.
//!
//! `outside-small check OLD NEW [THREADS]`: compares every entry of the two, and fails if one differs or one of them
//! has more (OLD is read three times at once).

use std::path::Path;
use std::process::ExitCode;

use outside::plcp::small::make::{check, make, Source};

fn run(args: &[String]) -> Result<(), String> {
    let threads = |i: usize| match args.get(i) {
        Some(x) => x.parse().ok().filter(|&t| t > 0).ok_or_else(|| format!("{x:?} is not a number of threads")),
        None => Ok(std::thread::available_parallelism().map_or(1, |n| n.get())),
    };
    let done = match args {
        [what, old, new, tables, ..] if what == "make" => {
            make(&Source(old.clone()), Path::new(new), Path::new(tables), threads(4)?)
        }
        [what, old, new, ..] if what == "check" => check(&Source(old.clone()), Path::new(new), threads(3)?),
        _ => return Err("outside-small make OLD|\"|COMMAND\" NEW TABLES [THREADS], or check OLD NEW [THREADS]".into()),
    };
    println!("{:#}", done.map_err(|e| e.to_string())?);
    Ok(())
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match run(&args) {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("outside-small: {e}");
            ExitCode::FAILURE
        }
    }
}
