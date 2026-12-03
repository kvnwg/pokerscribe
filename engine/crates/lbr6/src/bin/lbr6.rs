//! Plays LBR6 against a strategy and prints (or saves) the report.

use std::process::ExitCode;

fn main() -> ExitCode {
    lbr6::cli::main_with(std::env::args().skip(1), &lbr6::cli::opponents_only)
}
