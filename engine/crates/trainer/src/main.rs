//! The rented machine's one program. It is `blueprint`, every command of it and the cloud trainer, and it brings three
//! things that the `blueprint` crate can't have, because their crates stand on it:
//!
//! - **the council's weak players**, for a training whose spec asks for them (`training.weak_seats`);
//! - **`trainer lbr6 ...`**, the attacker (`lbr6::cli`), so that a job can test its own files before it goes on;
//! - **`trainer exam ...`**, the exam's program (`exam::cli`): a file at the exam's weak tables, beside another one on the same cards.

use std::process::ExitCode;

fn main() -> ExitCode {
    blueprint::weak_seats::bring(council::population::weak_seats);
    let mut args = std::env::args().skip(1);
    match args.next().as_deref() {
        Some("lbr6") => lbr6::cli::main_with(args, &lbr6::cli::opponents_only),
        Some("exam") => match exam::cli::main_with(args) {
            Ok(()) => ExitCode::SUCCESS,
            Err(e) => {
                eprintln!("{e}");
                ExitCode::FAILURE
            }
        },
        _ => blueprint::program::main(),
    }
}
