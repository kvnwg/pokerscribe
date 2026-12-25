//! The rented machine's one program. It is `blueprint`, every command of it and the cloud trainer, and it brings two
//! things that the `blueprint` crate can't have, because their crates stand on it:
//!
//! - **the council's weak players**, for a training whose spec asks for them (`training.weak_seats`);
//! - **`trainer lbr6 ...`**, the attacker (`lbr6::cli`), so that a job can test its own files before it goes on.

use std::process::ExitCode;

fn main() -> ExitCode {
    blueprint::weak_seats::bring(council::population::weak_seats);
    let mut args = std::env::args().skip(1);
    if args.next().as_deref() == Some("lbr6") {
        return lbr6::cli::main_with(args, &lbr6::cli::opponents_only);
    }
    blueprint::program::main()
}
